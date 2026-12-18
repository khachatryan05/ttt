$(document).ready(function(){
    // Регистрация
    $('#67').on('submit', function(e){
        e.preventDefault();
        if ($('#fullname').val().trim() === '' ||
            $('#password').val().trim() !== $('#confirm_password').val().trim()){
            alert('Проверьте имя и пароль');
            return;
        }
        $.ajax({
            url: '/api/user_register',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({
                name: $('#fullname').val(),
                password: $('#password').val(),
                email: $('#email').val()
            })
        }).done(function(){
            window.location.href = '/login';
        }).fail(function(xhr){
            var msg = xhr.responseJSON && xhr.responseJSON.error ? xhr.responseJSON.error : 'Ошибка регистрации';
            alert(msg);
        });
    });

    // Вход
    $('#login-form').on('submit', function(e){
        e.preventDefault();
        $.ajax({
            url: '/api/login',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({
                email: $('#username').val(),
                password: $('#password').val()
            })
        }).done(function(){
            window.location.href = '/profile';
        }).fail(function(xhr){
            var msg = xhr.responseJSON && xhr.responseJSON.error ? xhr.responseJSON.error : 'Ошибка входа';
            alert(msg);
        });
    });

    // Чат
    $('#chat-form').on('submit', function (e) {
        e.preventDefault();
        var text = $('#chat-input').val().trim();
        if (!text) return;

        var $msgs = $('#chat-messages');
        $msgs.append($('<div class="msg user"></div>').text(text));
        $('#chat-input').val('');
        $msgs.scrollTop($msgs[0].scrollHeight);

        $.ajax({
            url: '/api/chat',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ message: text })
        }).done(function (res) {
            $msgs.append($('<div class="msg bot"></div>').text(res.reply));
            $msgs.scrollTop($msgs[0].scrollHeight);
        }).fail(function () {
            $msgs.append($('<div class="msg bot"></div>').text('Ошибка: сервер не ответил'));
            $msgs.scrollTop($msgs[0].scrollHeight);
        });
    });

    // +100 рублей
    $('#deposit-btn').on('click', function(){
        $.ajax({
            url: '/api/deposit',
            method: 'POST',
            contentType: 'application/json'
        }).done(function(res){
            $('#balance-value').text(res.balance);
            alert('Баланс пополнен на 100 ₽ 🐶');
        }).fail(function(){
            alert('Не удалось пополнить баланс');
        });
    });
});