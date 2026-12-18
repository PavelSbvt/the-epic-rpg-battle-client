## RPG battle

Небольшая сетевая RPG-игра на Python (PyQt6 + socket), выполненная как учебный проект.

Клиент и сервер разделены на два независимых репозитория:
- **Клиент:** [the-epic-rpg-battle-client](https://github.com/PavelSbvt/the-epic-rpg-battle-client)
- **Сервер:** [the-epic-rpg-battle-server](https://github.com/PavelSbvt/the-epic-rpg-battle-server)

> Задание на Codewars: [Battle Kata](https://www.codewars.com/kata/66bdf9f511467a75cf5ff88b)

---

## Требования

* python 3.10+
* Windows 10/11

## Быстрый старт

### 0. Клонирование репозитория
1. Перейдите в папку, в которую будете клонировать репозиторий:
```powershell
cd C:\some-dir
```
2. Склонируйте репозиторий в эту папку:
```powershell
git clone https://github.com/PavelSbvt/the-epic-rpg-battle-client.git
```

Перейдите в папку проекта:
```powershell
cd C:\some-dir\the-epic-rpg-battle-client
```

> Если путь к проекту имеет пробелы, то возьмите его в кавычки: ```"C:\some-dir\the-epic-rpg-battle-client"```

Все команды выполняются в терминале из **корневой папки проекта**.

### 1. Создать и активировать виртуальное окружение

Все команды выполняются в терминале из **корневой папки проекта**.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Установить зависимости:

```bash
pip install -r requirements.txt
```

### 3. Запуск клиента

Для запуска битвы нужно запустить клиенты на двух разных компьютерах. 
На одном компьютере (любом) нужно запустить сервер - [инструкция](https://github.com/PavelSbvt/the-epic-rpg-battle-server/blob/server-master/readme.md)

```powershell
python src/main.py
```

### 4. Подключение

Запустите приложение и в окне клиента в поле ввода введите Ipv4 адрес сервера,
нажмите кнопку "подключиться к серверу", затем кнопку "войти". Ожидайте подключение второго игрока.

<img src="docs/images/readme/client-window.png" alt="client-window" width="400">

*Окно клиента*

![game-window](docs/images/readme/game-window.png)

*Окно игры*

### 5. Сборка
Установить pyinstaller (для сборки exe):
```bash
pip install pyinstaller
```

Собрать exe файл с помощью pyinstaller:
```bash
pyinstaller EpicRPG.spec
```
