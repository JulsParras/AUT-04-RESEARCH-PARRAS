# Step 1: Import necessary libraries and modules
from data_analysis import load_data, clean_data

#animation
from flask import send_from_directory, abort
import os

#graphs
import plotly.express as px
import plotly.graph_objects as go

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
  LoginManager,
  current_user,
  login_user,
  login_required,
  logout_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
# Step 2: Import forms and models
from forms import RegisterForm, LoginForm
from models import db, User, Student

import os

###########
app = Flask(__name__)
DATASET_PATH = os.path.join(app.root_path, r"C:\Users\JULIANNA\Downloads\drive_log.csv\driving_log.csv")



# 3
app = Flask(__name__, instance_relative_config=True)

# 4
current_working_directory = os.getcwd()
static_folder_path = app.static_folder
print(f"DEBUG: Current working directory (os.getcwd()): {current_working_directory}")
print(f"DEBUG: Flask static folder (app.static_folder): {static_folder_path}")
print(f"DEBUG: Does static folder exist at app.static_folder?\n{os.path.isdir(static_folder_path)}")
css_file_path = os.path.join(static_folder_path, 'css', 'style.css')
image_file_path = os.path.join(static_folder_path, 'images', 'TUP.png')
print(f"DEBUG: Expected style.css path: {css_file_path}")


print(f"DEBUG: Does style.css exist at expected path?\n{os.path.exists(css_file_path)}")
print(f"DEBUG: Expected TUP.png path: {image_file_path}")
print(f"DEBUG: Does TUP.png exist at expected path?\n{os.path.exists(image_file_path)}")

# 5
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 6
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login' # redirect to login if unauthorized
# Step 7: User loader function required by Flask-Login
@login_manager.user_loader

def load_user(user_id):
 return User.query.get(int(user_id))



# Step 8: Define app routes
# Home route
@app.route('/')
def home():
 return render_template('home.html')

# About page
@app.route('/about')
def about():
 return render_template('about.html')

# Contact page
@app.route('/contact')
def contact():
 return render_template('contact.html')

# Register new user

# Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

      
        # Prevent Duplicate Email Registration
        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
             print("DUPLICATE EMAIL DETECTED")

             form.email.errors.append("This email is already registered.")
             return render_template('register.html', form=form)
              


        hashed_pw = generate_password_hash(form.password.data)
        user = User(email=form.email.data, password=hashed_pw)

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)



# Login existing user
@app.route('/login', methods=['GET', 'POST'])
def login():
  form = LoginForm()
  if form.validate_on_submit():
    user = User.query.filter_by(email=form.email.data).first()
    if user and check_password_hash(user.password, form.password.data):
      login_user(user)
      flash("Logged in successfully.")
      return redirect(url_for('students'))
    else:
      flash("Invalid email or password.")
  return render_template('login.html', form=form)

# Logout user
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out successfully.", "success")
    return render_template('logout.html')



# Display all students (sorted alphabetically)
@app.route('/students')
@login_required
def students():
    student_list = Student.query.order_by(Student.full_name.asc()).all()

    return render_template('students.html', students=student_list)


# Add new student
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
 name = request.form['name']
 email = request.form['email']
 student = Student(full_name=name, email=email)
 db.session.add(student)
 db.session.commit()
 return redirect(url_for('students'))


# Delete a student
@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
 student = Student.query.get_or_404(id)
 db.session.delete(student)
 db.session.commit()
 return redirect(url_for('students'))


#dash

@app.route('/dashboard')
@login_required
def dashboard():
    df = load_data(DATASET_PATH)
    cleaned_df = clean_data(df)

    if cleaned_df is None:
        flash("Unable to load the dataset.")
        return redirect(url_for('home'))

    # Static Graph 1: Steering vs Speed
    scatter_fig = px.scatter(
        cleaned_df,
        x='steering',
        y='speed',
        title='Steering Input vs. Vehicle Speed',
        labels={
            'steering': 'Steering Input',
            'speed': 'Speed'
        },
        opacity=0.5
    )

    # Static Graph 2: Steering Distribution
    steering_fig = px.histogram(
        cleaned_df,
        x='steering',
        title='Steering Input Distribution',
        labels={'steering': 'Steering Input'},
        nbins=30
    )

    # Static Graph 3: Speed Distribution
    speed_fig = px.histogram(
        cleaned_df,
        x='speed',
        title='Vehicle Speed Distribution',
        labels={'speed': 'Speed'},
        nbins=30
    )

    graph_config = {'displayModeBar': True}

    return render_template(
        'dashboard.html',
        total_observations=len(cleaned_df),
        avg_steering=cleaned_df['steering'].mean(),
        avg_speed=cleaned_df['speed'].mean(),

        scatter_graph=scatter_fig.to_html(
            full_html=False, include_plotlyjs='cdn',
            config=graph_config
        ),
        steering_graph=steering_fig.to_html(
            full_html=False, include_plotlyjs=False,
            config=graph_config
        ),
        speed_graph=speed_fig.to_html(
            full_html=False, include_plotlyjs=False,
            config=graph_config
        )
    )
###############

@app.route('/animations/<filename>')
@login_required
def serve_animation(filename):
    allowed_files = ['animated_scatter.html', 'steering_line.html']

    if filename not in allowed_files:
        abort(404)

    return send_from_directory(
        os.path.join(app.root_path, 'animations'),
        filename
    )



# Step 9: Run the application and create the database if not yet created
if __name__ == '__main__':
   if not os.path.exists(os.path.join(app.instance_path, 'app.db')):
     os.makedirs(app.instance_path, exist_ok=True)
     with app.app_context():
       db.create_all()
   app.run(debug=True)




# Add 404 Error Handler to app.py
@app.errorhandler(404)
def page_not_found(e):
  return render_template('404.html'), 404
