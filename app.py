from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy

import factorial
from factorial import *

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:taDfaz-3rindo-motcoq@localhost:3307/api_test'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

my_db = SQLAlchemy(app)

# Database model
class AnalysisResults(my_db.Model):
    __tablename__ = "analysis_results"
    id = my_db.Column(my_db.Integer, primary_key=True)
    algorithm = my_db.Column(my_db.String(50), nullable=False)
    items = my_db.Column(my_db.Integer, nullable=False)
    steps = my_db.Column(my_db.Integer, nullable=False)
    start_time = my_db.Column(my_db.Float, nullable=False)
    end_time = my_db.Column(my_db.Float, nullable=False)
    total_time = my_db.Column(my_db.Float, nullable=False)
    time_complexity = my_db.Column(my_db.String(20), nullable=False)
    graph_image_path = my_db.Column(my_db.Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "algorithm": self.algorithm,
            "items": self.items,
            "steps": self.steps,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_time": self.total_time,
            "time_complexity": self.time_complexity,
            "graph_image_path": self.graph_image_path
        }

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

    algo = str(request.args.get('algo'))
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

@app.route("/api/save_analysis", methods=['POST'])
def save_analysis():
    """
    Save analysis results to the database
    Expects JSON payload with: algo, items, steps, start_time, end_time, 
    total_time_ms, time_complexity, path_to_graph
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['algo', 'items', 'steps', 'start_time', 'end_time', 
                          'total_time_ms', 'time_complexity', 'path_to_graph']
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields
            }), 400
        
        # Create new analysis record
        new_analysis = AnalysisResults(
            algorithm=data['algo'],
            items=data['items'],
            steps=data['steps'],
            start_time=data['start_time'],
            end_time=data['end_time'],
            total_time=data['total_time_ms'],
            time_complexity=data['time_complexity'],
            graph_image_path=data['path_to_graph']
        )
        
        # Add to database
        my_db.session.add(new_analysis)
        my_db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Analysis saved successfully',
            'id': new_analysis.id
        }), 201
        
    except Exception as e:
        my_db.session.rollback()
        return jsonify({
            'error': 'Failed to save analysis',
            'details': str(e)
        }), 500

@app.route("/api/retrieve_analysis", methods=['GET'])
def retrieve_analysis():
    """
    Retrieve analysis results by ID
    Expects query parameter: id
    """
    try:
        analysis_id = request.args.get('id')
        
        if not analysis_id:
            return jsonify({
                'error': 'Missing required parameter: id'
            }), 400
        
        # Query database for analysis
        analysis = AnalysisResults.query.get(int(analysis_id))
        
        if not analysis:
            return jsonify({
                'error': 'Analysis not found',
                'id': analysis_id
            }), 404
        
        # Return analysis data
        return jsonify(analysis.to_dict()), 200
        
    except ValueError:
        return jsonify({
            'error': 'Invalid ID format. ID must be an integer'
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'Failed to retrieve analysis',
            'details': str(e)
        }), 500

if __name__ == '__main__':
    # Create database tables if they don't exist
    with app.app_context():
        my_db.create_all()
    app.run()