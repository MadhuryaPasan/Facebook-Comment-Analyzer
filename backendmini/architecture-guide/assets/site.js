(() => {
  const root = document.documentElement;
  const theme = document.getElementById('map-theme');
  const savedTheme = localStorage.getItem('backendmini-docs-theme');
  const applyTheme = value => { root.dataset.theme = value; if (theme) theme.value = value; localStorage.setItem('backendmini-docs-theme', value); };
  applyTheme(savedTheme === 'dark' ? 'dark' : 'light');
  theme?.addEventListener('change', () => applyTheme(theme.value));

  const sidebar = document.getElementById('sidebar');
  const menu = document.getElementById('menu-button');
  const scrim = document.getElementById('nav-scrim');
  const closeMenu = () => { sidebar?.classList.remove('is-open'); scrim.hidden = true; menu?.setAttribute('aria-expanded','false'); };
  menu?.addEventListener('click', () => { const open = !sidebar.classList.contains('is-open'); sidebar.classList.toggle('is-open',open); scrim.hidden = !open; menu.setAttribute('aria-expanded',String(open)); });
  scrim?.addEventListener('click',closeMenu);

  document.querySelectorAll('pre').forEach(pre => {
    if (!pre.querySelector('code')) return;
    const button = document.createElement('button');
    button.type='button'; button.className='copy-button'; button.textContent='Copy';
    button.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(pre.querySelector('code').innerText);button.textContent='Copied';setTimeout(()=>button.textContent='Copy',1200)}catch{button.textContent='Select code';setTimeout(()=>button.textContent='Copy',1200)}});
    pre.append(button);
  });

  const content = document.getElementById('doc-content');
  const toc = document.getElementById('page-toc');
  if (content && toc) {
    const headings = [...content.querySelectorAll('h2,h3')];
    for (const [index, heading] of headings.entries()) {
      if (!heading.id) heading.id = heading.textContent.toLowerCase().trim().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'') + '-' + index;
      const link = document.createElement('a'); link.href='#'+heading.id; link.textContent=heading.textContent; link.className=heading.tagName.toLowerCase()==='h3'?'level-3':''; toc.append(link);
    }
    if ('IntersectionObserver' in window) {
      const links = [...toc.querySelectorAll('a')];
      const observer = new IntersectionObserver(entries => { for (const entry of entries) if (entry.isIntersecting) { links.forEach(a=>a.classList.toggle('is-active',a.hash==='#'+entry.target.id)); } },{rootMargin:'-8% 0px -78% 0px'});
      headings.forEach(h=>observer.observe(h));
    }
  }

  const docs = [
    {title:'Documentation map',url:'documentation-map.html',text:'Diataxis tutorials how-to reference explanation'},
    {title:'C4 diagrams',url:'c4.html',text:'System context container component architecture'},
    {title:'OpenAPI guide',url:'openapi.html',text:'Swagger ReDoc schema FastAPI JSON'},
    {title:'Overview',url:'index.html',text:'Project scope FastAPI Meta Graph API Ollama no database audiences'},
    {title:'For teams and stakeholders',url:'for-teams.html',text:'Non-technical summary report meaning limits data flow'},
    {title:'Getting started',url:'getting-started.html',text:'Python uv environment access token Page ID Graph Explorer install Ollama run API docs'},
    {title:'API reference',url:'api-reference.html',text:'All routes request examples pagination DTO responses and errors posts comments replies report'},
    {title:'Architecture',url:'architecture.html',text:'Folder structure file connections function flow middleware startup'},
    {title:'Graph API client',url:'graph-client.html',text:'GraphClient fields methods request pagination paging.next after errors models'},
    {title:'Comment report',url:'comment-report.html',text:'CommentReport TypeSafeClient system_one Ollama issues sentiment urgency spam no_message'},
    {title:'Developer guide',url:'developer-guide.html',text:'Add endpoint router service DTO schema Pydantic GraphClient errors'},
    {title:'Code review',url:'code-review.html',text:'CORS duplicate helper exception dependency response_model'},
    {title:'PDFs and publishing',url:'resources.html',text:'PDF preview Meta setup API guide GitHub Pages'},
    {title:'GET /api/v1/posts',url:'api-reference.html#get-posts',text:'Posts pagination_size after get_all max_results since until'},
    {title:'GET /api/v1/posts/page',url:'api-reference.html#get-page',text:'Page information FBPage'},
    {title:'GET /api/v1/posts/{post_id}',url:'api-reference.html#get-post',text:'Single post FBPost'},
    {title:'GET /api/v1/posts/{post_id}/comments/page',url:'api-reference.html#get-comments-page',text:'Comments pagination since until order after get_all max_results'},
    {title:'GET /api/v1/posts/{post_id}/comment-threads',url:'api-reference.html#comment-threads',text:'include_replies none flat nested max_threads'},
    {title:'GET /api/v1/comments/{comment_id}/replies/page',url:'api-reference.html#get-replies-page',text:'Replies pagination since until order after get_all max_results'},
    {title:'GET /api/v1/comments/{comment_id}',url:'api-reference.html#get-comment',text:'Single comment FBComment'},
    {title:'POST /api/v1/comments/{comment_id}/replies',url:'api-reference.html#create-reply',text:'Create reply message body 201'},
    {title:'DELETE /api/v1/comments/{comment_id}',url:'api-reference.html#delete-comment',text:'Delete comment reply'},
    {title:'GET /api/v1/reports/posts/{post_id}/commentreport',url:'api-reference.html#comment-report',text:'Report classify comments Ollama decision model'},
    {title:'GraphClient.get_all_posts',url:'graph-client.html#pagination',text:'get_all after cursor max_results pagination_size'},
    {title:'CommentReport.create_report',url:'comment-report.html#classification',text:'classify comments counts IDs no_message spam'}
  ];
  const search = document.getElementById('docs-search');
  const results = document.getElementById('search-results');
  const renderResults = () => {
    if (!search || !results) return;
    const q = search.value.trim().toLowerCase();
    if (!q) { results.hidden=true; results.replaceChildren(); return; }
    const matches=docs.filter(item=>(item.title+' '+item.text).toLowerCase().includes(q)).slice(0,9);
    results.replaceChildren();
    if (!matches.length) { const p=document.createElement('p');p.className='empty-search';p.textContent='No matching page or route.';results.append(p); }
    for (const item of matches) { const a=document.createElement('a');a.href=item.url;a.setAttribute('role','option');a.innerHTML=`${item.title}<small>${item.text.split(' ').slice(0,8).join(' ')}</small>`;results.append(a); }
    results.hidden=false;
  };
  search?.addEventListener('input',renderResults);
  search?.addEventListener('keydown',event=>{if(event.key==='Enter'){const first=results?.querySelector('a');if(first)location.href=first.href;}if(event.key==='Escape'){results.hidden=true;search.blur();}});
  document.addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){event.preventDefault();search?.focus();search?.select();}});
  document.addEventListener('click',event=>{if(!event.target.closest('.search-wrap')&&results)results.hidden=true;});

  const routeFilter=document.getElementById('route-filter');
  routeFilter?.addEventListener('input',()=>{const q=routeFilter.value.toLowerCase();let visible=0;document.querySelectorAll('.api-entry').forEach(entry=>{const show=entry.dataset.search.toLowerCase().includes(q);entry.hidden=!show;if(show)visible++;});const empty=document.getElementById('route-empty');if(empty)empty.hidden=visible>0;});

})();

(() => {
  if (!('HTMLDialogElement' in window)) return;
  for (const button of document.querySelectorAll('[data-expand-map]')) {
    const map = button.nextElementSibling;
    if (!map?.classList.contains('endpoint-map')) continue;
    button.hidden = false;
    button.addEventListener('click', () => {
      const placeholder = document.createComment('map location');
      map.before(placeholder);
      const dialog = document.createElement('dialog');
      dialog.className = 'map-dialog';
      const header = document.createElement('div');
      header.className = 'map-dialog-header';
      const title = document.createElement('strong');
      title.textContent = 'Connected developer map';
      const close = document.createElement('button');
      close.type = 'button';
      close.className = 'map-expand';
      close.textContent = 'Close';
      close.addEventListener('click', () => dialog.close());
      header.append(title, close);
      dialog.append(header, map);
      document.body.append(dialog);
      dialog.addEventListener('close', () => {
        placeholder.replaceWith(map);
        dialog.remove();
        button.focus();
      }, {once: true});
      dialog.showModal();
    });
  }
})();
