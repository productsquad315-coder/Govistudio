with open('projekte/barlage/index.html', encoding='utf-8') as f:
    html = f.read()
i = html.find('Blindflug')
print(html[max(0,i-100):i+150])
