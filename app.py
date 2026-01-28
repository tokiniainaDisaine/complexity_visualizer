from flask import Flask, render_template, request, jsonify

import factorial
from factorial import *

app = Flask(__name__)

@app.route("/")
def index():
    return render_template('index.html')

@app.route("/analyze")
def encode_plot():
    algorithms_dict = {
        "linear": linear,
        "bubble": bubble,
        "binary": binary,
        "nested": nested,
    }

    algo = request.args.get('algo')
    n = int(request.args.get('n'))
    steps = int(request.args.get('steps'))

    start_time = time.time()
    fig, ax = plt.subplots(figsize=(14, 6))
    time_complexity_visualizer(algorithms_dict[algo], 10, n, steps)

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    end_time = time.time()

    total_time = end_time - start_time

    return jsonify({
        'algorithm': algo,
        'n': n,
        'steps': steps,
        'total_time': total_time,
        'image': "data:image/png;base64," + encoded
    })

app.run()