"""Build the report's navigation from its actual heading hierarchy."""
from html import escape
from lxml import html


def sidebar(tree):
    groups = {'본문': [], '보조 자료·원문': []}
    parent = None
    for heading in tree.xpath('.//h2 | .//h3'):
        identifier = heading.get('id') or heading.getparent().get('id')
        if not identifier:
            raise ValueError('A report heading needs an explicit navigation target.')
        item = dict(identifier=identifier, title=''.join(heading.itertext()), children=[])
        if heading.tag == 'h2':
            parent = item
            group = '보조 자료·원문' if identifier in ['supplement', 'references'] else '본문'
            groups[group].append(item)
        else:
            if parent is None:
                raise ValueError('A subsection needs a preceding main heading.')
            parent['children'].append(item)

    def entries(items):
        output = '<ul>'
        for item in items:
            output += '<li><a href="#'+escape(item['identifier'])+'">'+escape(item['title'])+'</a>'
            if item['children']:
                output += entries(item['children'])
            output += '</li>'
        return output+'</ul>'

    title = ''.join(tree.xpath('./header/h1')[0].itertext())
    content = '''<aside class="report-sidebar" aria-label="목차">
<div class="nav-brand"><a class="nav-title" href="#report-start">'''+escape(title)+'''</a>
<button class="nav-toggle" type="button" aria-controls="report-toc" aria-expanded="false">목차</button></div>
<nav id="report-toc" aria-label="보고서 목차">'''
    for name, items in groups.items():
        content += '<div class="toc-group"><p class="toc-group-title">'+name+'</p>'+entries(items)+'</div>'
    content += '''</nav><div class="document-tools"><button type="button" id="print-report">인쇄 / PDF 저장</button></div></aside>'''
    return content


SCRIPT = '''<script>
(() => {
  const sidebar = document.querySelector('.report-sidebar');
  const toggle = document.querySelector('.nav-toggle');
  const links = Array.from(document.querySelectorAll('#report-toc a'));
  toggle.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    sidebar.classList.toggle('toc-open', open);
  });
  const markCurrent = id => links.forEach(link => {
    if (link.hash === '#'+id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  const reveal = () => {
    if (!location.hash) return;
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target) return;
    let changed = false;
    for (let node = target.parentElement; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS' && !node.open) { node.open = true; changed = true; }
    }
    markCurrent(id);
    if (changed) requestAnimationFrame(() => target.scrollIntoView({block:'start'}));
  };
  links.forEach(link => link.addEventListener('click', () => {
    toggle.setAttribute('aria-expanded', 'false');
    sidebar.classList.remove('toc-open');
    requestAnimationFrame(reveal);
  }));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && sidebar.classList.contains('toc-open')) {
      toggle.setAttribute('aria-expanded', 'false');
      sidebar.classList.remove('toc-open');
      toggle.focus();
    }
  });
  window.addEventListener('hashchange', reveal);
  reveal();
  const targets = links.map(link => {
    const target = document.getElementById(link.hash.slice(1));
    return {id: link.hash.slice(1), heading: target.matches('h2,h3') ? target : target.querySelector('h2,h3')};
  }).filter(target => target.heading);
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting)
        .sort((a,b) => a.boundingClientRect.top-b.boundingClientRect.top);
      if (visible.length) markCurrent(targets.find(target => target.heading === visible[0].target).id);
    }, {rootMargin:'-12% 0px -70% 0px'});
    targets.forEach(target => observer.observe(target.heading));
  }
  document.getElementById('print-report').addEventListener('click', () => window.print());
  let closedDetails = [];
  window.addEventListener('beforeprint', () => {
    closedDetails = Array.from(document.querySelectorAll('details:not([open])'));
    closedDetails.forEach(node => node.open = true);
  });
  window.addEventListener('afterprint', () => closedDetails.forEach(node => node.open = false));
})();
</script>'''
