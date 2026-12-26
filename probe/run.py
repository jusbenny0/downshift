import sys, time, threading, http.server, functools
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
b = sys.argv[1]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory='probe')
H2 = type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None, '__init__': lambda s, *a, **k: http.server.SimpleHTTPRequestHandler.__init__(s, *a, directory='probe', **k)})
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), H2); threading.Thread(target=srv.serve_forever, daemon=True).start()
if b == 'chrome':
    o = webdriver.ChromeOptions(); o.add_argument('--no-sandbox'); d = webdriver.Chrome(options=o)
elif b == 'firefox': d = webdriver.Firefox()
else: d = webdriver.Safari()
print(d.capabilities['browserName'], d.capabilities['browserVersion'])
main = d.current_window_handle
def keys(*k):
    a = ActionChains(d)
    for x in k: a.send_keys(x)
    a.perform()
def el(i): return d.execute_script('return el(arguments[0])', i)
def newwin(t):
    d.switch_to.new_window(t); time.sleep(.7); d.close(); d.switch_to.window(main); time.sleep(.4)
def stab(): ActionChains(d).key_down(Keys.SHIFT).send_keys(Keys.TAB).key_up(Keys.SHIFT).perform()
S = [
 ('new tab', '', lambda: newwin('tab')), ('new window', '', lambda: newwin('window')),
 ('Tab next', '', lambda: keys(Keys.TAB)), ('Shift+Tab', '', stab),
 ('Tab as last element', '&last', lambda: keys(Keys.TAB)),
 ('Tab into iframe', '&frame', lambda: keys(Keys.TAB)),
 ('click iframe', '&frame', lambda: ActionChains(d).move_to_element(el('frame')).click().perform()),
 ('click plain text', '', lambda: el('plain').click()), ('click input', '', lambda: el('next').click()),
 ('programmatic blur()', '', lambda: d.execute_script("el('t').blur()")),
 ('programmatic focus elsewhere', '', lambda: d.execute_script("el('next').focus()")),
 ('shadow Tab next', '&shadow=1', lambda: keys(Keys.TAB)), ('shadow Tab last', '&shadow=1&last', lambda: keys(Keys.TAB)),
 ('shadow+env Tab next', '&shadow=env', lambda: keys(Keys.TAB)), ('shadow+env Tab last', '&shadow=env&last', lambda: keys(Keys.TAB)),
 ('shadow+env new tab', '&shadow=env', lambda: newwin('tab')),
 ("return to window", "", lambda: newwin("tab")),
]
for name, q, act in S:
    print('##', name)
    for v, kind in (('base', 'select'), ('fix', 'select'), ('fix', 'combobox')):
        try:
            d.get(f'http://127.0.0.1:8765/{v}.html?kind={kind}{q}'); time.sleep(.4)
            d.execute_script("el('t').focus()"); keys(Keys.ARROW_DOWN); time.sleep(.1); keys(Keys.ARROW_DOWN); time.sleep(.15)
            pre = d.execute_script('return [st.isOpen, st.highlightedIndex]')
            d.execute_script('log.length=0'); act(); time.sleep(.3)
            print(f'  {v:4} {kind:8} pre={pre} open,selected=', d.execute_script('return [st.isOpen, selected]'), d.execute_script('return log'))
        except Exception as e:
            print(f'  {v:4} {kind:8} ERR', str(e).splitlines()[0][:200])
            d.switch_to.window(d.window_handles[0]); main = d.current_window_handle
d.quit()
