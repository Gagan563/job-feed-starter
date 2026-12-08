"""GET /jobs?city=Pune&q=analyst  ->  JSON list of fresher jobs, newest first."""
from flask import Flask, jsonify, request

from jobfeed.feed import load, search

def create_app(jobs=None):
    app = Flask(__name__)
    data = jobs if jobs is not None else load()

    @app.get("/jobs")
    def jobs_endpoint():
        # fresher_only defaults to true; ?fresher_only=false returns every post.
        flag = request.args.get("fresher_only", "true").strip().lower()
        fresher_only = flag not in ("false", "0", "no")
        results = search(
            data,
            city=request.args.get("city"),
            role_contains=request.args.get("q"),
            fresher_only=fresher_only,
        )
        return jsonify(results)

    @app.get("/")
    def index():
        return jsonify({"service": "jobfeed", "try": "/jobs?city=Pune&q=analyst"})

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
