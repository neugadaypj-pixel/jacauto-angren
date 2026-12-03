/* Пока в GitHub Pages не включён Enforce HTTPS: уводим с http на https,
   иначе заявки блокируются CORS и cookie/формы работают небезопасно. */
(function () {
    var h = location.hostname;
    if (location.protocol === 'http:' && h !== 'localhost' && h !== '127.0.0.1' && h.indexOf('192.168.') !== 0) {
        location.replace('https:' + location.href.slice(5));
    }
})();
