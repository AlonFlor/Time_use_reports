import tkinter as tk
import datetime
import os
import sys

activities_dictionary = {}
activities_file_loc = "activities_list.txt"
activities_file = open(activities_file_loc, 'r', encoding='utf-8')
for line in activities_file:
    line2 = line.strip()
    current_activity = line2.split(", ")
    activities_dictionary[current_activity[0]] = {'main_color' : current_activity[1], 'color2' : current_activity[2], 'recorded_total_time' : 0, 'total_time_label' : None}
activities_file.close()
activities_dictionary["Sign off"] = {'main_color' : None, 'color2' : None}

session_history = []

def get_days(in_day):
    days = []
    current_day = in_day
    days.append(current_day)
    day_of_week = (current_day.weekday() + 1) % 7
    while day_of_week > 0:
        current_day = current_day - datetime.timedelta(days = 1)
        day_of_week = (current_day.weekday() + 1) % 7
        days.append(current_day)
    return days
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
def update_recorded_total_time(new_now):
    if len(session_history) > 0:
        prev_activity_index = len(session_history)-1
        prev_activity_start, prev_activity = session_history[prev_activity_index]
        if prev_activity == "Sign off":
            return
        activities_dictionary[prev_activity]['recorded_total_time'] += int((new_now - prev_activity_start).total_seconds())
        if activities_dictionary[prev_activity]['total_time_label'] is not None:
            activities_dictionary[prev_activity]['total_time_label']['text'] = datetime.timedelta(seconds=activities_dictionary[prev_activity]['recorded_total_time'])

in_day = datetime.datetime.now()
if len(sys.argv) > 1:
    year_str,month_str,day_str = sys.argv[1].split("-")
    in_day = in_day.replace(year=int(year_str), month=int(month_str), day=int(day_str), hour=23, minute=59, second=59)
days = get_days(in_day)
for current_day in days:
    to_open = current_day.strftime("%Y-%m-%d") + ".timereport"
    read_records(to_open)
    update_recorded_total_time(current_day)
    session_history.clear()

start_date = days[len(days)-1].strftime("%Y-%m-%d")
end_date = (days[len(days)-1] + datetime.timedelta(days = 6)).strftime("%Y-%m-%d")
name = "Week of " + start_date + " to " + end_date

outfile = open("weekly reports/" + name + ".txt", 'w', encoding='utf-8')
total_signed_on = 0
for activity in activities_dictionary:
    if activity != "Sign off":
        total_signed_on += activities_dictionary[activity]['recorded_total_time']
        hours = int(activities_dictionary[activity]['recorded_total_time'] / 3600)
        minutes = int((activities_dictionary[activity]['recorded_total_time'] - 3600*hours) / 60)
        seconds = activities_dictionary[activity]['recorded_total_time'] - 3600*hours - 60*minutes
        outfile.write(activity + ("\t" * (2-int(len(activity)/8))) +"\t"+str(hours)+" h\t"+str(minutes)+" min\n")
total_signed_off = int((in_day - days[len(days)-1].replace(hour=0, minute=0, second=0)).total_seconds()) - total_signed_on
hours = int(total_signed_off / 3600)
minutes = int((total_signed_off - 3600*hours) / 60)
seconds = total_signed_off - 3600*hours - 60*minutes
outfile.write("Signed off" +"\t\t"+str(hours)+" h\t"+str(minutes)+" min\n")
outfile.close()
#now.strftime("%Y-%m-%d")

