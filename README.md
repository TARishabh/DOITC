# DOITC_BACKEND


## PRE Installation Instructions
* Before Cloning the Repository, you must have PostGreSql,PgAdmin installed.


* After installation, Create a `.env` file in the root of the project, and store the PostGreSql database details in the file with the code:
* POSTGRES_DB = UHAUTO
* POSTGRES_USER = postgres 
* POSTGRES_PASSWORD = 'your postgres password'
* POSTGRES_HOST = localhost
* SECRET_KEY_RAZORPAY = 'razorpay secret key'
* SECRET_KEY_CLIENT = 'razorpay secret key'
* FAST2SMS = 'fast2sms API key'

## PGADMIN INSTRUCTIONS

* Open Pgadmin and write password for your pgadmin, then right click on Servers, then click on Register, then Server.
* Name it UH_AUTOMATION, after then go to Connections in same register window, in hostname give the 'your_hostname', then write postgresSQL password and save it.
* Now right click on UH_AUTOMATION server and go to create Database, and name it UHAUTO and save it.
* For more help, check this:
* https://youtu.be/FKcn8R-pfSM 

## Installation Instructions

* Install virtualenv in your computer with the command:
```
pip install virtualenv
```
* Create a Virtual environment with the command:
```
virtualenv <envname> 
```
OR 
```
python -m virtualenv <nameOfEnv>
```
* Once your virtual env is created, Activate it in your windows powershell with the command:
```
<envname>/Scripts/Activate.ps1
```
* Now after activation of venv, go back to your project directory with the command:
```
c:/Users/test/scrapping/scrapenv/Scripts/Activate.ps1
```
* After moving to directory, copy the requrirements.txt from repository and paste in your project directory folder.

* Now install all the requrired libraries for the project with the command:
```
pip install -r .\requrirements.txt
```
* Now, Clone this repository to your local system.

* For cloning you can use VSCode extension Git Pull Requests and for more help you can check:
* https://youtu.be/_ynMa2XlRgk

## About Django-Rest-Framework

* In `model.models.py`, you will find all the tables requrired to run the project.

* In `model.manager.py`, you will find custom manager. Making custom manager is important because if not, then django will use its own default manager, which asks for username, but since we have use phone_number instead of username.

* In `model.admin.py`, you will find the admin panel registration for the model.

* In `events.serializers.py`, you will find the model name and fields we are passing for serializing.

* In `events.views.py`, you will find all the http methods allowed to the user and filtering functions for listing, updating task.

* `uh_automation.urls.py` file consists of all the urls which will be called by the user.


## Working of Django-Rest-Framework

* Django-Rest-Framework uses the Framework in which, whenever a user hits a url, and if the url is present in the `urls.py` file.

*  The `urls.py` code hits the `views.py` file and checks all the http methods and fields.

* The fields are coming from `serializers.py` file, only those fields are passed in `views.py` file which are serialized in `serializers.py`.

## Running Code

* Once you have cloned the repository, run following commands:

```
python manage.py makemigrations
```

```
python manage.py migrate
```

* Now create a superuser, with the command:

```
python manage.py createsuperuser
```
This time Django will ask you for Phone number and password....


* Once you have created a superuser, start the server with the command:

```
python manage.py runserver
```
