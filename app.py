from flask import Flask, render_template, request, session
import csv
import time

app = Flask(__name__)
app.secret_key = "cfai_project"


def bubble_sort(arr):
    a = arr.copy()

    for i in range(len(a) - 1):
        for j in range(len(a) - i - 1):
            if a[j]["speed"] > a[j + 1]["speed"]:
                a[j], a[j + 1] = a[j + 1], a[j]

    return a


def merge_sort(arr):
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2

    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    return merge(left, right)


def merge(left, right):
    result = []

    i = 0
    j = 0

    while i < len(left) and j < len(right):

        if left[i]["speed"] < right[j]["speed"]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


@app.route("/", methods=["GET", "POST"])
def home():

    vehicles = session.get("vehicles", [])

    bubble_result = []
    merge_result = []
    challans = []

    bubble_time = 0
    merge_time = 0

    if request.method == "POST":

        action = request.form.get("action")

        if action == "display":

            file = request.files["vehicleFile"]

            vehicles = []

            csv_data = file.stream.read().decode("UTF8").splitlines()

            reader = csv.DictReader(csv_data)

            for row in reader:

                vehicles.append({
                    "car": row["VehicleNumber"],
                    "speed": int(row["Speed"])
                })

            session["vehicles"] = vehicles

        elif action == "analyze":

            vehicles = session.get("vehicles", [])

            start = time.perf_counter()
            bubble_result = bubble_sort(vehicles)
            bubble_time = (time.perf_counter() - start) * 1000

            start = time.perf_counter()
            merge_result = merge_sort(vehicles)
            merge_time = (time.perf_counter() - start) * 1000

            for vehicle in vehicles:
                if vehicle["speed"] > 80:
                    challans.append(vehicle)

    return render_template(
        "index.html",
        vehicles=vehicles,
        bubble_result=bubble_result,
        merge_result=merge_result,
        bubble_time=round(bubble_time, 4),
        merge_time=round(merge_time, 4),
        challans=challans
    )


if __name__ == "__main__":
    app.run(debug=True)