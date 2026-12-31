// Stores the comments shown on the kitchen options page. It keeps them in this project's own storage
// and has no access to your email, files or anything else in your Google account.
var KEY = '__KEY__'; // lets the owner remove comments; keep it private
var MAX = 300;

function doGet() { return reply({ ok: true, comments: all() }); }

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    var d = JSON.parse(e.postData.contents), store = PropertiesService.getScriptProperties();
    if (d.remove) {
      if (d.key !== KEY) return reply({ ok: false, error: 'key' });
      store.deleteProperty('c_' + String(d.remove));
      return reply({ ok: true, comments: all() });
    }
    var name = clean(d.name, 60), text = clean(d.text, 2000), view = clean(d.view, 400);
    if (d.trap || !name || !text) return reply({ ok: false, error: 'empty' });
    var cache = CacheService.getScriptCache(), recent = Number(cache.get('recent') || 0);
    if (recent >= 20) return reply({ ok: false, error: 'busy' });
    if (all().length >= MAX) return reply({ ok: false, error: 'full' });
    var at = Date.now(), id = at + '_' + Math.floor(Math.random() * 1e6);
    store.setProperty('c_' + id, JSON.stringify({ id: id, at: at, name: name, text: text, view: view }));
    cache.put('recent', String(recent + 1), 600);
    return reply({ ok: true, comments: all() });
  } catch (err) {
    return reply({ ok: false, error: 'failed' });
  } finally { lock.releaseLock(); }
}

function clean(s, n) { return String(s == null ? '' : s).trim().slice(0, n); }
function all() {
  var p = PropertiesService.getScriptProperties().getProperties();
  return Object.keys(p).filter(function (k) { return k.indexOf('c_') === 0; })
    .map(function (k) { return JSON.parse(p[k]); }).sort(function (a, b) { return b.at - a.at; });
}
function reply(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
