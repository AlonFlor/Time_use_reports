'''
GUI plan:
    Left: clickable colored timer labels
    Right: current stopwatch
    Bottom: timeline of the day
        hours marked and labeled, with smaller markings for half-hour markings, and with smaller markings for 10-minute intervals
        elements of the timeline are color-coded to match colored timer labels
        line is 24 hours, from midnight to midnight

what the thingy does:
    when a timer is pressed, the date and time is stored with that label
    only start times are recorded
    records the data onto a file with the present day's date
        the file is updated fully every time a timer is pressed
        when the program is closed, the file records the sign-off time at the end
    read-only mode
        reads a file from the archive, displays it
        display is with the normal GUI as in the read-write case, except that the timer labels are not clickable
            and there is no current timer displayed
    in case of crash
        probably no way to write a sign-off time in the file for the crash
        maybe the window closing protocol will cause it to be automatically written?
        regardless: a sign-on after the computer is restored have to be added to the file, and unintentional time should be added there too
'''
import tkinter as tk
import datetime
import os
import sys

print("args:", sys.argv)

font_size = 25

activities_dictionary = {}
activities_file_loc = "" #this gets filled in before setup_activities_dictionary is called

def setup_activities_dictionary():
    activities_file = open(activities_file_loc, 'r', encoding='utf-8')
    for line in activities_file:
        line2 = line.strip()
        current_activity = line2.split(", ")
        activities_dictionary[current_activity[0]] = {'main_color' : current_activity[1], 'color2' : current_activity[2], 'recorded_total_time' : 0, 'total_time_label' : None}
    activities_file.close()
    activities_dictionary["Sign off"] = {'main_color' : None, 'color2' : None}

session_history = []

def update_recorded_total_time(new_now):
    if len(session_history) > 0:
        prev_activity_index = len(session_history)-1
        prev_activity_start, prev_activity = session_history[prev_activity_index]
        if prev_activity == "Sign off":
            return
        time_diff = int((new_now - prev_activity_start).total_seconds())
        if time_diff < 0:
            print("time diff <0. Times: ", new_now, prev_activity_start)
            exit(1)
        activities_dictionary[prev_activity]['recorded_total_time'] += time_diff
        if activities_dictionary[prev_activity]['total_time_label'] is not None:
            activities_dictionary[prev_activity]['total_time_label']['text'] = datetime.timedelta(seconds=activities_dictionary[prev_activity]['recorded_total_time'])
def update_records(new_choice):
    if not read_only:
        if len(session_history) > 0:
            if session_history[len(session_history)-1][1] == new_choice:
                return
        #get data
        now = datetime.datetime.now()
        #update real-time label
        stopwatch_activity_label["text"] = new_choice
        stopwatch_activity_label["bg"] = activities_dictionary[new_choice]['main_color']
        stopwatch_activity_label["fg"] = activities_dictionary[new_choice]['color2']
        #update total time of previous activity
        update_recorded_total_time(now)
        #update session history
        session_history.append((now, new_choice))
        #write updated session history
        file_to_update_loc = now.strftime("%Y-%m-%d") + ".timereport"
        file_to_update = open(file_to_update_loc, 'w', encoding='utf-8')
        for start_time, activity in session_history:
            file_to_update.write(start_time.strftime("%H:%M:%S") + " - " + activity + "\n")
        file_to_update.close()
        #update weekly records
        os.popen("time_use_report_weekly.py")

def read_records(file_loc):
    #get data
    if os.path.exists(file_loc):
        file = open(file_loc, 'r', encoding='utf-8')
        for line in file:
            a_date_time = datetime.datetime.now()
            time, activity = line.strip().split(" - ")
            hour_str, minute_str, second_str = time.split(":")
            hour_int = int(hour_str)
            minute_int = int(minute_str)
            second_int = int(second_str)
            a_date_time = a_date_time.replace(hour=hour_int, minute=minute_int, second=second_int)
            update_recorded_total_time(a_date_time)
            session_history.append((a_date_time, activity))
        file.close()

#choose if read-only, open records from chosen day (today if no day is chosen)
to_open = None
read_only = False
activities_file_loc = "activities_list3.txt"
old_window = False


if len(sys.argv) > 1:
    to_open = sys.argv[1]
    print(to_open)
    read_from = sys.argv[1].rfind("\\") + 1
    to_open = to_open[read_from:]

    now = datetime.datetime.now()
    if now.strftime("%Y-%m-%d") != to_open[:-11]:
        read_only = True
        
        #use the second old activities list for dates before 23 August 2026.
        to_open_date = datetime.datetime.strptime(to_open[:to_open.rindex(".")], "%Y-%m-%d")
        activites_list_change_date = datetime.datetime(2026, 8, 23)
        if to_open_date < activites_list_change_date:
            activities_file_loc = "activities_list2.txt"
            old_window = True
        
        #use the first old activities list for dates before 15 Feb 2026.
        to_open_date = datetime.datetime.strptime(to_open[:to_open.rindex(".")], "%Y-%m-%d")
        activites_list_change_date = datetime.datetime(2026, 2, 15)
        if to_open_date < activites_list_change_date:
            activities_file_loc = "activities_list.txt"
else:
    now = datetime.datetime.now()
    to_open = now.strftime("%Y-%m-%d") + ".timereport"

setup_activities_dictionary()
read_records(to_open)


#create window
window = tk.Tk()
window.title(f"Time Use Reports - Python {sys.version_info.major}.{sys.version_info.minor}")
main_space = tk.Frame(master=window)
top_space = tk.Frame(master=main_space)
activities_space = tk.Frame(master=top_space, highlightbackground="black", highlightthickness=1)
stopwatch_space = tk.Frame(master=top_space, highlightbackground="black", highlightthickness=1)
timeline_space = tk.Frame(master=main_space, highlightbackground="black", highlightthickness=1)

top_label_date = datetime.datetime.strptime(to_open[:-11], "%Y-%m-%d").strftime("%d %b %Y")
top_label = tk.Label(master=main_space, font=("Arial", font_size), text="Time Use Report - "+ top_label_date)
top_label.pack()



#build activities_space
def make_choice_button(in_text, row_num):
    button = tk.Button(master=activities_space, font=("Arial", font_size), text=in_text, height=1, bg=activities_dictionary[in_text]['main_color'], fg=activities_dictionary[in_text]['color2'], command=lambda : update_records(in_text))
    button.grid(row=row_num, column=0, sticky="news")#pack(fill=tk.BOTH)
def add_activity(activity_name, row_num):
    make_choice_button(activity_name, row_num)
    activities_dictionary[activity_name]['total_time_label'] = tk.Label(master = activities_space, font=("Arial", font_size), text=datetime.timedelta(seconds=activities_dictionary[activity_name]['recorded_total_time']), height=1)
    activities_dictionary[activity_name]['total_time_label'].grid(row=row_num, column=1)#pack(fill=tk.BOTH)
activities_label = tk.Label(master = activities_space, font=("Arial", font_size), text="Activities")
activities_label.grid(row=0, column=0)
total_time_stopwatches_label = tk.Label(master = activities_space, font=("Arial", font_size), text="Total times")
total_time_stopwatches_label.grid(row=0, column=1)
count=1
for entry in activities_dictionary:
    if entry != "Sign off":
        add_activity(entry, count)
        count += 1


#build stopwatch_space
stopwatch_top_label = tk.Label(master=stopwatch_space, font=("Arial", font_size), text="Current activity:")
stopwatch_label_frame = tk.Frame(master=stopwatch_space)
stopwatch_activity_label = tk.Label(master=stopwatch_space, font=("Arial", font_size), text="")
stopwatch_top_label.pack()
stopwatch_label_frame.pack()
stopwatch_activity_label.pack()

stopwatch = tk.Label(master = stopwatch_space, font=("Arial", font_size), text="0:00:00")
stopwatch.pack()
if (not read_only) and len(session_history) > 0:
    current_activity = session_history[len(session_history) -1][1]
    if current_activity != "Sign off":
        stopwatch_activity_label["text"] = current_activity
        stopwatch_activity_label["bg"] = activities_dictionary[current_activity]['main_color']
        stopwatch_activity_label["fg"] = activities_dictionary[current_activity]['color2']
if read_only:
    stopwatch_top_label["text"] = "Read-only report"
    stopwatch_activity_label["text"] = ""
    stopwatch["text"] = ""

spacing = 20
amount = 144
def get_timeline_location(input_datetime):
    elapsed_time = (input_datetime - input_datetime.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds()
    pixels_per_sec = float(spacing*amount)/float(24*3600)
    return int(elapsed_time * pixels_per_sec)

def draw_on_timeline(location, color):
    timeline_space_display.create_rectangle(location,60,location, 100, outline=color)

def draw_timeline():
    length_of_pixel_interval = 24*3600/(amount*spacing)
    session_history_index = None
    
    now_time = datetime.datetime.now()
    now_location = get_timeline_location(now_time)
    
    for number in range(amount*spacing):
        current_time_location = number
        current_color = None
        for time, activity in session_history:
            location = get_timeline_location(time)
            if current_time_location >= location:
                current_color = activities_dictionary[activity]['main_color']
            if (not read_only) and (current_time_location >= now_location):
                current_color = None
        if current_color is not None:
            draw_on_timeline(current_time_location, current_color)

def draw_timeline_labels():
    for i in range(amount):
        y_depth = 10
        y_buffer = 35
        if i % 3 == 0:
            y_depth = 15
        if i % 6 == 0:
            y_depth = 35
            y_buffer = 25
            hour_text = str(int(i/6)) + ":00 AM"
            if i/6 == 12:
                hour_text = "12:00 noon"
            elif i/6 > 12:
                hour_text = str(int(i/6) - 12) + ":00 PM"
            if i==0:
                timeline_space_display.create_text(spacing*i, 15, text=hour_text, fill="black", font=("Times 14"), anchor=tk.W)
            else:
                timeline_space_display.create_text(spacing*i, 15, text=hour_text, fill="black", font=("Times 14"))
        timeline_space_display.create_rectangle(spacing*i,y_buffer,spacing*i, y_buffer + y_depth, outline='black')
    timeline_space_display.create_rectangle(0,y_buffer,spacing*amount, y_buffer, outline='black')
timeline_space_display = tk.Canvas(master=timeline_space, highlightbackground="black", highlightthickness=1, scrollregion=(0,0,spacing*amount,500))
draw_timeline_labels()
draw_timeline()

#redraw timeline
def redraw_timeline():
    draw_timeline_labels()
    draw_timeline()
redraw_timeline_button = tk.Button(master=stopwatch_space, font=("Arial", font_size), text="Redraw timeline", height=1, command=redraw_timeline)
redraw_timeline_button.pack(side=tk.BOTTOM)

#scroll to current time
def rescroll_timeline():
    now_time = datetime.datetime.now()
    now_time_seconds = (now_time - now_time.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds()
    now_time_seconds_frac = now_time_seconds / 86400. - 0.15
    timeline_space_display.xview_moveto(str(now_time_seconds_frac))
rescroll_timeline()
rescroll_timeline_button = tk.Button(master=stopwatch_space, font=("Arial", font_size), text="Scroll to present time", height=1, command=rescroll_timeline)
rescroll_timeline_button.pack(side=tk.BOTTOM)

def make_frame_x_scrollable(frame, target):
    x_scroller = tk.Scrollbar(master = frame, orient='horizontal')
    target.config(xscrollcommand = x_scroller.set)
    x_scroller.config(command=target.xview)
    x_scroller.pack(side = tk.BOTTOM, fill=tk.X)
make_frame_x_scrollable(timeline_space, timeline_space_display)
timeline_space_display.pack(fill=tk.BOTH, expand=True)



def update_time():
    now_time = datetime.datetime.now()
    
    if(len(session_history) > 0):
        #midnight loop-around
        if now_time.strftime("%Y-%m-%d") != session_history[0][0].strftime("%Y-%m-%d"):
            #sign off in old file
            yesterday = session_history[0][0].strftime("%Y-%m-%d")
            yesterday_file_to_close = open(yesterday + ".timereport", 'a', encoding='utf-8')
            yesterday_file_to_close.write("23:59:59 - Sign off\n")
            yesterday_file_to_close.close()
            #clear timeline
            timeline_space_display.delete('all')
            draw_timeline_labels()
            #write current activity as opening of new file
            latest = session_history[len(session_history) - 1][1]
            file_to_update = open(now_time.strftime("%Y-%m-%d") + ".timereport", 'w', encoding='utf-8')
            file_to_update.write("00:00:00" + " - " + latest + "\n")
            file_to_update.close()
            #reset session history for the new day
            session_history.clear()
            midnight_time = now_time.replace(hour=0, minute=0, second=0, microsecond=0)
            session_history.append((midnight_time, latest))
            #write current day in top label
            today = now_time.strftime("%Y-%m-%d")
            top_label['text'] = "Time Use Report - "+ now_time.strftime("%d %b %Y")
            #reset stopwatches
            for activity in activities_dictionary:
                if activity != "Sign off":
                    activities_dictionary[activity]['recorded_total_time'] = 0
                    activities_dictionary[activity]['total_time_label']['text'] = datetime.timedelta(seconds=0)
            #update weekly report
            os.popen("time_use_report_weekly.py "+yesterday)

        #update timeline and stopwatches
        current_activity_start, current_activity = session_history[len(session_history)-1]
        color = activities_dictionary[current_activity]['main_color']
        if color is not None:
            #update stopwatch in stopwatch_space
            elapsed_time = now_time - current_activity_start
            elapsed_time_int = int(elapsed_time.total_seconds())
            stopwatch['text'] = datetime.timedelta(seconds=elapsed_time_int)#.strftime("%H:%M:%S")

            #update total time stopwatch in activities_space
            activities_dictionary[current_activity]['total_time_label']['text'] = datetime.timedelta(seconds=activities_dictionary[current_activity]['recorded_total_time'] + elapsed_time_int)

            #update timeline in timeline_space
            timeline_location = get_timeline_location(now_time)
            draw_on_timeline(timeline_location, color)
    window.after(1000, update_time)

#finish building window
activities_space.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
stopwatch_space.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False)
top_space.pack(side=tk.TOP)
timeline_space.pack(fill=tk.BOTH, expand=True)
main_space.pack(side=tk.TOP, fill=tk.BOTH, expand=True)


#update weekly summary to account for yesterday's time spent signed off (point is to update last week's summary if today is Sunday)
os.popen("time_use_report_weekly.py "+(datetime.datetime.now()-datetime.timedelta(days=1)).strftime("%Y-%m-%d"))
#update today's weekly summary (in case the previous line's update was for this week's weekly summary, to make this week's summary up to date)
os.popen("time_use_report_weekly.py")

def quit_program():
    update_records("Sign off")
    window.destroy()

if not read_only:
    window.after(1000, update_time)
window.protocol("WM_DELETE_WINDOW", quit_program)
if old_window:
    window.geometry("900x750")
    window.minsize(900, 750)
else:
    window.geometry("900x817")
    window.minsize(900, 817)
window.mainloop()
