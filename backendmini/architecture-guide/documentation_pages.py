"""Additional documentation pages and the overview diagram."""
from html import escape


def overview() -> str:
    nodes = [
        ("caller", "API caller", ["Postman / browser"], 24, 52, "entry"),
        ("app", "FastAPI app", ["app/main.py"], 400, 52, "service"),
        ("router", "Routers", ["app/modules/*/router.py"], 776, 52, "service"),
        ("service", "Services", ["app/modules/*/service.py"], 776, 236, "service"),
        ("graph", "GraphClient", ["libs/meta_graph_client/", "client.py"], 400, 236, "broker"),
        ("meta", "Meta Graph API", ["Facebook Page data"], 24, 236, "external"),
        ("report", "CommentReport", ["libs/comment_analyzer/", "report.py"], 776, 420, "service"),
        ("ollama", "Ollama", ["TypeSafe decision model"], 400, 420, "external"),
    ]
    edges = [
        ("caller", "app", "http", "M 244 90 H 400", 322, 78, "HTTP request", "middle"),
        ("app", "router", "python", "M 620 90 H 776", 698, 78, "mounts /api/v1", "middle"),
        ("router", "service", "python", "M 886 128 V 236", 874, 184, "calls service", "end"),
        ("service", "graph", "python", "M 776 274 H 620", 698, 262, "client.get_*()", "middle"),
        ("graph", "meta", "graph", "M 400 274 H 244", 322, 262, "Graph request", "middle"),
        ("service", "report", "python", "M 886 312 V 420", 874, 366, "report route", "end"),
        ("report", "ollama", "model", "M 776 458 H 620", 698, 446, "system_one()", "middle"),
    ]
    parts = ['<svg class="overview-svg" viewBox="0 0 1020 520" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="backend-overview-title backend-overview-desc">',
             '<title id="backend-overview-title">Backend request architecture</title>',
             '<desc id="backend-overview-desc">Requests pass through the app, routers, and services. Services call GraphClient or CommentReport.</desc>',
             '<defs><marker id="backend-overview-arrow" markerWidth="8" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="context-stroke"/></marker></defs>']
    for src, dst, kind, path, x, y, label, anchor in edges:
        parts.append(f'<g data-from="{src}" data-to="{dst}" data-kind="{kind}"><path d="{path}" marker-end="url(#backend-overview-arrow)"/><text class="edge-label" x="{x}" y="{y}" text-anchor="{anchor}">{escape(label)}</text></g>')
    for key, name, lines, x, y, role in nodes:
        parts.append(f'<g data-node="{key}" data-role="{role}" aria-label="{escape(name)}"><rect class="node-box" x="{x}" y="{y}" width="220" height="76" rx="6"/><text class="name" x="{x+12}" y="{y+24}">{escape(name)}</text>')
        for i, line in enumerate(lines):
            parts.append(f'<text class="purpose" x="{x+12}" y="{y+44+i*15}">{escape(line)}</text>')
        parts.append('</g>')
    return ''.join(parts) + '</svg>'


def diagram_row(title: str, items: list[tuple[str, str]], links: list[str]) -> str:
    parts = [f'<figure class="c4-figure"><figcaption>{escape(title)}</figcaption><div class="c4-row">']
    for i, (name, detail) in enumerate(items):
        if i:
            parts.append(f'<div class="c4-link"><span>{escape(links[i-1])}</span><b aria-hidden="true">→</b></div>')
        parts.append(f'<div class="c4-box"><strong>{escape(name)}</strong><small>{escape(detail)}</small></div>')
    return ''.join(parts) + '</div></figure>'


DIATAXIS = """
<h2>Choose a type of guide</h2>
<p>Diátaxis groups documentation by what the reader needs to do. Use these links to find the right page.</p>
<div class="card-grid">
 <a class="card card-link" href="getting-started.html"><strong>Tutorial</strong><span>Run the backend and make your first request.</span></a>
 <a class="card card-link" href="developer-guide.html"><strong>How-to guide</strong><span>Add a route, change a model, or extend the client.</span></a>
 <a class="card card-link" href="api-reference.html"><strong>Reference</strong><span>Look up paths, parameters, and responses.</span></a>
 <a class="card card-link" href="architecture.html"><strong>Explanation</strong><span>Understand how files and calls connect.</span></a>
</div>
<h2>Find information by role</h2>
<ul><li>API users can start with <a href="getting-started.html">Getting started</a> and use the <a href="api-reference.html">API reference</a>.</li>
<li>Developers can use the <a href="developer-guide.html">Developer guide</a>, <a href="graph-client.html">Graph client reference</a>, and <a href="architecture.html">Architecture</a>.</li>
<li>Teams can read <a href="for-teams.html">For teams and stakeholders</a> and <a href="comment-report.html">Comment report</a> for report meanings and limits.</li></ul>
<h2>Maintain the guides</h2>
<p>When a route changes, update its reference entry and examples. Update the architecture diagram if the call path changes. Keep setup steps in the getting-started guide.</p>
<p>See the <a href="https://diataxis.fr/">Diátaxis documentation framework</a> for the four types of content.</p>
"""

C4 = """
<h2>Read the diagrams</h2>
<p>These diagrams use the C4 approach. Each view shows the system at a different level. Arrows describe the main direction of a call.</p>
<h2>System context</h2>
<p>The backend serves API callers. It requests Facebook data from Meta and sends comment text to the configured Ollama model for reports.</p>
{context}
<h2>Container view</h2>
<p>The FastAPI application is the runnable backend. GraphClient and CommentReport are Python libraries inside the application.</p>
{container}
<h2>Component view</h2>
<p>Feature routers call services. Services use the Graph client for Meta data. The report service also uses CommentReport.</p>
{component}
<h2>Code view</h2>
<p>For posts, the router passes the shared client to <code>PostService.get_all_posts()</code>. The service calls <code>GraphClient.get_all_posts()</code>. The response uses <code>PostPageResponseDTO</code>, which extends <code>FBPostPage</code>.</p>
{codeview}
<h2>Request flow</h2>
<p>For the order of calls and return values, open the <a href="api-reference.html">API reference</a> and select an endpoint. The <a href="architecture.html">Architecture page</a> shows the shared flow and file paths.</p>
<p>See the <a href="https://c4model.com/">C4 model guide</a> for diagram types and notation.</p>
"""

C4 = C4.format(
    codeview=(
        diagram_row("Post request calls", [("get_posts()", "app/modules/posts/router.py"), ("PostService.get_all_posts()", "app/modules/posts/service.py"), ("GraphClient.get_all_posts()", "libs/meta_graph_client/client.py")], ["calls", "calls"]) +
        diagram_row("Response model inheritance", [("PostPageResponseDTO", "app/modules/posts/models/schemas.py"), ("FBPostPage", "libs/meta_graph_client/models.py")], ["extends"])
    ),
    context=(
        diagram_row("API access", [("API caller", "Person or client app"), ("Meta Graph API Backend", "Facebook comment analysis")], ["HTTP"]) +
        diagram_row("Facebook data", [("Meta Graph API Backend", "Requests Page data"), ("Meta Graph API", "External system")], ["Graph API"]) +
        diagram_row("Report classification", [("Meta Graph API Backend", "Sends comment text"), ("Ollama", "Runs the decision model")], ["Model request"])
    ),
    container=(
        diagram_row("Application", [("API caller", "HTTP client"), ("Meta Graph API Backend", "Python / FastAPI")], ["HTTP"]) +
        diagram_row("Facebook data", [("Meta Graph API Backend", "Python application"), ("Meta Graph API", "Facebook data")], ["Graph requests"]) +
        diagram_row("Model calls", [("Meta Graph API Backend", "Python application"), ("Ollama", "Local model server")], ["Model requests"])
    ),
    component=(
        diagram_row("Post and comment data", [("Feature router", "app/modules/*/router.py"), ("Feature service", "app/modules/*/service.py"), ("GraphClient", "libs/meta_graph_client/client.py")], ["calls", "calls"]) +
        diagram_row("Report processing", [("Report router", "app/modules/report/router.py"), ("ReportService", "app/modules/report/service.py"), ("CommentReport", "libs/comment_analyzer/report.py")], ["calls", "calls"])
    ),
)

OPENAPI = """
<h2>Open the live reference</h2>
<p>Start the backend, then open <a href="http://127.0.0.1:8000/docs">Swagger UI</a>. FastAPI also serves the <a href="http://127.0.0.1:8000/openapi.json">OpenAPI JSON document</a> and <a href="http://127.0.0.1:8000/redoc">ReDoc</a> by default.</p>
<p>These links work when the local backend is running. See <a href="getting-started.html">Getting started</a> for the start command.</p>
<h2>Read an operation</h2>
<p>In Swagger UI, expand an operation to see its method, path, parameters, and response schema. Select Try it out to send a request.</p>
<h3>Example with posts</h3>
<pre><code>GET /api/v1/posts?pagination_size=25</code></pre>
<p>The route requests one Meta page. To request the next page, pass the returned <code>next_cursor</code> as <code>after</code>. Set <code>get_all=true</code> to follow pages automatically.</p>
<pre><code>GET /api/v1/posts?get_all=true&amp;max_results=100</code></pre>
<p><code>max_results</code> caps the total in all-pages mode. See the <a href="api-reference.html#get-posts">posts reference</a> for all parameters.</p>
<h2>Where the schema comes from</h2>
<p>The route declares <code>PostPageResponseDTO</code> as its response model. FastAPI uses route annotations and Pydantic models to generate the OpenAPI document.</p>
<pre><code>app/modules/posts/router.py
  get_posts() → PostService.get_all_posts()
app/modules/posts/models/schemas.py
  PostPageResponseDTO → FBPostPage</code></pre>
<p>When you change a field, update the model and check the generated schema in <code>/docs</code>. Add the same behavior to the static API reference.</p>
<h2>Download the schema</h2>
<p>The site includes a snapshot of the app's <a href="assets/openapi.json" download>OpenAPI JSON</a>. Use it with tools that import OpenAPI files. The live <code>/openapi.json</code> reflects the running app.</p>
<p>After you change routes or models, regenerate the snapshot from the repository root with the command below.</p>
<pre><code>uv run --project backendmini python backendmini/architecture-guide/export_openapi.py</code></pre>
<h2>Reference sources</h2>
<p>See the <a href="https://spec.openapis.org/oas/latest.html">OpenAPI Specification</a> and <a href="https://fastapi.tiangolo.com/features/">FastAPI features</a> for schema generation.</p>
"""
