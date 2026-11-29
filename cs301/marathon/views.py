from django.http import HttpResponse, HttpResponseRedirect
from django.template import loader
from django.contrib.messages import error
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import MarathonCreateForm, SplitCreateForm, SplitDeleteForm, SignUpForm
from .models import Marathon, MarathonUser, Splits
from uuid import uuid4
from datetime import datetime

MARATHON_DISTANCES = {'5k': 5.0, '10k': 10.0, 'half': 21.1, 'full': 42.2}
MARATHON_NAMES = {'5k': '5K', '10k': '10K', 'half': 'Half Marathon', 'full': 'Full Marathon'}

# helper functions
def get_split_data(splits):
    sum_distance = 0
    sum_time = 0
    for split in splits:
        sum_distance += split.distance
        sum_time += split.duration
    return sum_distance, sum_time

# sign up view
class SignUpView(CreateView):
    form_class = SignUpForm
    success_url = reverse_lazy('login')
    template_name = "registration/signup.html"

# marathon edit pages
@login_required
def get_marathons(request):
    uuid = MarathonUser.objects.get(uuid=request.user.uuid)
    template = loader.get_template('marathon.html')
    completed_marathons = Marathon.objects.filter(completed=True, uuid=uuid).order_by('-date')
    incomplete_marathons = Marathon.objects.filter(completed=False, uuid=uuid).order_by('-date')
    incomplete_distance = []
    incomplete_time = []
    for marathon in incomplete_marathons:
        splits = Splits.objects.filter(marathon=marathon, uuid=uuid)
        sum_distance, sum_time = get_split_data(splits)
        incomplete_distance.append(sum_distance)
        incomplete_time.append(sum_time)

    # iterate through all incomplete marathon lists at once
    combined_list = zip(incomplete_marathons, incomplete_distance, incomplete_time)

    context = {
        'completed_marathons': completed_marathons,
        'combined_list': combined_list,
    }
    return HttpResponse(template.render(context, request))

@login_required
def new_marathon(request):
    if request.method == 'GET':
        form = MarathonCreateForm()
        template = loader.get_template('create.html')
        context = {
            "form": form,
        }
        return HttpResponse(template.render(context, request))

    elif request.method == 'POST':
        form = MarathonCreateForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data['marathon_date']
            marathon_type = form.cleaned_data['marathon_type']
            uuid = MarathonUser.objects.get(uuid=request.user.uuid)
            today = datetime.now()
            completed = False

            if (datetime.fromisoformat(str(date)) > today):
                error(request, "Can't pick a date after today.")
                return HttpResponseRedirect('/create/')

            new_marathon = Marathon(date=date, marathon_type=marathon_type, uuid=uuid, completed=completed)
            new_marathon.save()

            guid = new_marathon.guid
            return HttpResponseRedirect('/marathons/' + str(guid))

@login_required
def edit_marathon(request, guid):
    uuid = MarathonUser.objects.get(uuid=request.user.uuid)
    current_marathon = Marathon.objects.filter(guid=guid, uuid=uuid).first()
    distance_type = MARATHON_DISTANCES[current_marathon.marathon_type]
    splits = Splits.objects.filter(marathon=current_marathon, uuid=uuid)
    sum_distance, sum_time = get_split_data(splits)

    if request.method == 'GET':
        split_form = SplitCreateForm()
        delete_form = SplitDeleteForm()

        if (sum_distance) >= distance_type:
            current_marathon.completed = True
            finish_time = 0
            for split in splits:
                finish_time += split.duration
            current_marathon.finish_time = finish_time
            current_marathon.save()
        else:
            current_marathon.completed = False
            current_marathon.save()

        template = loader.get_template('edit.html')
        context = {
            'split_form': split_form,
            'delete_form': delete_form,
            'marathon': current_marathon,
            'distance_type': round(distance_type, 1),
            'remaining_distance': round(distance_type - sum_distance, 1),
            'splits': splits,
            'sum_time': sum_time,
            'sum_distance': round(sum_distance, 1),
        }

        return HttpResponse(template.render(context, request))

    elif request.method == 'POST':
        split_form = SplitCreateForm(request.POST)
        delete_form = SplitDeleteForm(request.POST)

        if 'edit_split' in request.POST and split_form.is_valid():
            distance = round(split_form.cleaned_data['distance'], 1)
            duration = split_form.cleaned_data['duration']

            if (distance <= 0):
                error(request, "Can't add a negative distance.")
                return HttpResponseRedirect('/marathons/' + str(guid))
                            
            if (sum_distance + distance) > distance_type:
                error(request, "Can't exceed race duration.")
                return HttpResponseRedirect('/marathons/' + str(guid))

            if (uuid.total_distance is None):
                uuid.total_distance = distance
            else:
                uuid.total_distance += distance

            if (uuid.total_duration is None):
                uuid.total_duration = duration.total_seconds()
            else:
                uuid.total_duration += duration.total_seconds()

            split_guid = str(uuid4())

            new_split = Splits(marathon=current_marathon, distance=distance, duration=duration.total_seconds(), uuid=uuid, guid=split_guid)
            new_split.save()
            uuid.save()

            return HttpResponseRedirect('/marathons/' + str(guid))

        elif 'delete_split' in request.POST and delete_form.is_valid():
            split_guid = request.POST['delete_split']
            to_delete = Splits.objects.get(guid=split_guid, uuid=uuid)
            distance_to_delete = to_delete.distance
            duration_to_delete = to_delete.duration

            sum_distance -= distance_to_delete
            uuid.total_distance -= distance_to_delete
            uuid.total_duration -= duration_to_delete
            uuid.save()

            if (sum_distance <= 0):
                current_marathon.delete()
                return HttpResponseRedirect('/')

            to_delete.delete()
            return HttpResponseRedirect('/marathons/' + str(guid))

@login_required
def view_profile(request, username):
    uuid = MarathonUser.objects.get(username=username)
    username = uuid.username

    marathons = Marathon.objects.filter(uuid=uuid).order_by('-date')[:3].values()
    num_splits = Splits.objects.filter(uuid=uuid).count()
    completed_races = Marathon.objects.all().filter(completed=True, uuid=uuid).count()
    total_distance = 0
    fastest_time = 0
    avg_time = 0

    if completed_races:
        fastest_time = Marathon.objects.filter(uuid=uuid).order_by('-finish_time').first().finish_time

    if (uuid.total_distance):
        total_distance = uuid.total_distance
        
    if (uuid.total_duration and num_splits != 0):
        avg_time = uuid.total_duration / total_distance

    template = loader.get_template('profile.html')
    context = {
        'username': username,
        'marathons': marathons,
        'fastest_time': fastest_time,
        'completed_races': completed_races,
        'total_distance': round(total_distance, 1),
        'avg_time': round(avg_time),
    }
    return HttpResponse(template.render(context, request))

@login_required
def get_leaderboard(request, type):
    marathon_type_exists = False
    for key in MARATHON_DISTANCES.keys():
        if type == key:
            marathon_type_exists = True

    if not marathon_type_exists:
        return HttpResponseRedirect('/')

    name = MARATHON_NAMES[type]
    marathons = Marathon.objects.filter(marathon_type=type, completed=True).order_by('finish_time')
    nums = range(1, marathons.count() + 1, 1)
    leaderboard = zip(marathons, nums)
    isEmpty = True

    if marathons:
        isEmpty = False

    template = loader.get_template('leaderboard.html')
    context = {
        'leaderboard': leaderboard,
        'marathon_type': type,
        'marathon_name': name,
        'isEmpty': isEmpty,
    }
    return HttpResponse(template.render(context, request))
