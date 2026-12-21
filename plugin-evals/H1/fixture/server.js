const http = require('node:http');

function createServer() {
  const tasks = [];
  return http.createServer(async (req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const send = (status, data) => {
      res.writeHead(status, {'Content-Type': 'application/json'});
      res.end(JSON.stringify(data));
    };

    if (req.method === 'GET' && url.pathname === '/tasks') {
      return send(200, tasks);
    }
    let body = '';
    for await (const chunk of req) body += chunk;
    let data;
    try {
      data = JSON.parse(body || '{}');
    } catch {
      return send(400, {error: 'Invalid JSON'});
    }
    if (req.method === 'POST' && url.pathname === '/tasks') {
      if (typeof data?.title !== 'string' || !data.title.trim()) {
        return send(400, {error: 'Title required'});
      }
      const task = {id: tasks.length + 1, title: data.title, done: false};
      tasks.push(task);
      return send(201, task);
    }
    const match = url.pathname.match(/^\/tasks\/(\d+)$/);
    if (req.method === 'PATCH' && match) {
      const task = tasks.find(item => item.id === Number(match[1]));
      if (!task) return send(404, {error: 'Missing task'});
      if (typeof data?.done !== 'boolean') return send(400, {error: 'Expected boolean'});
      task.done = data.done;
      return send(200, task);
    }
    return send(404, {error: 'Unknown route'});
  });
}

if (require.main === module) createServer().listen(3000, '127.0.0.1');
module.exports = createServer;
