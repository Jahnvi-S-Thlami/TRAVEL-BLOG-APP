from flask import Flask , render_template,request,url_for,session,redirect,flash
from flask_sqlalchemy import SQLAlchemy
import json
from datetime import *
import math
from flask_login import LoginManager, login_user,logout_user,login_required,current_user,UserMixin
app=Flask(__name__)
with open("config.json","r") as c:
    param=json.load(c) ["parameters"]
if (param['local_server']):
        app.config['SQLALCHEMY_DATABASE_URI']=param['local_uri']
else :
         app.config['SQLALCHEMY_DATABASE_URI']=param['prod_uri']   
app.config["SECRET_KEY"]="12345678910111213141516"

db=SQLAlchemy(app)
login_manager=LoginManager()
login_manager.login_view='login'
login_manager.init_app(app)
@login_manager.user_loader
def load_user(user_id):
     return Users.query.get(user_id)
class Contact(db.Model):
    sno=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(150))
    email=db.Column(db.String(200))
    message=db.Column(db.String(300))
    date=db.Column(db.Date)
class Post(db.Model):
     post_id=db.Column('post_id',db.Integer,primary_key=True)
     title=db.Column(db.String(100))
     subtitle=db.Column(db.String(200))
     location=db.Column(db.String(50))
     author=db.Column(db.String(30))
     date_posted=db.Column(db.Date)
     image=db.Column(db.String(150))
     content_1=db.Column(db.Text)
     content_2=db.Column(db.Text)
     slug=db.Column(db.String(100),unique=True)
class Users(UserMixin,db.Model):
     id=db.Column(db.Integer,primary_key=True)     
     name=db.Column(db.String(150),nullable=False)
     email=db.Column(db.String(200),nullable=False)
     username=db.Column(db.String(150),nullable=False)
     password=db.Column(db.String(200),nullable=False)
@app.route('/')
def home():
    db.session.commit()
    post_data=Post.query.all()
    n=5
    last=math.ceil(len(post_data)/n)
    page=request.args.get('page')
    if(not str(page).isnumeric()):
         page=1
    page=int(page)
    j=(page-1)*n
    pst=post_data[j:j+n] 
    if page==1:
         prev="#"
         next="/?page="+str(page+1)   
    elif page==last:
         next="#"
         prev="?page="+str(page-1)     
    else:
         prev="/?page="+str(page-1)   
         next="/?page="+str(page+1)     
    return render_template("home.html", posts=pst,param=param,prev=prev,next=next)
@app.route("/post/<slug>",methods=["GET"])
def post(slug):
    post=Post.query.filter_by(slug=slug).first()
    return render_template("post.html", post=post,param=param)
@app.route("/about")
def about():
    return render_template("about.html", param=param)
admin_username="Jaani@123"     
admin_pwd="Jaani@123"
@app.route("/login",methods=["GET","POST"])
def login():
    global admin
    if request.method=="POST":
         admin=False
         user_name=request.form["username"]
         pwd=request.form["password"]
         user=Users.query.filter_by(username=user_name).first()
         if user_name==admin_username and pwd==admin_pwd:
              admin=True
              
              return redirect(url_for("dashboard"))

         elif user and user.password==pwd:
              
              login_user(user)  
              return redirect(url_for('dashboard'))
         else:
              flash('Please check your login details and try again!')
              return redirect(url_for('login'))
    return render_template("login.html", param=param)
@app.route("/contact_us" , methods=["GET","POST"])
def contact_us():
    if(request.method=="POST"):
        Name=request.form.get("name")
        Email=request.form.get("email")
        Message=request.form.get("message")
        newcontact=Contact(name=Name,email=Email,message=Message,date=datetime.today().date())
        db.session.add(newcontact)
        db.session.commit()
    return render_template("contact_us.html", param=param)
@app.route("/admin")

def dashboard():
       style=""
       if admin:
            current_user.name="admin"
            posts=Post.query.filter_by().all()
            contacts=Contact.query.filter_by().all()
            
       else:
            user=current_user.name
            posts=Post.query.filter_by(author=user).all()
            contacts=Contact.query.filter_by().all()
            style="dislplay:none;"
       return render_template("admin/admin.html",posts=posts,style=style,contacts=contacts)
@app.route("/editpost/<string:post_id>",methods=["GET","POST"])     
def edit(post_id):
     print("EDIT")
     if request.method=="POST":     
          Title=request.form["title"]
          Subtitle=request.form["subtitle"]
          Location=request.form["location"]
          Author=current_user.name
          Date=datetime.now()
          Image_url=request.form["image_url"]
          Content1=request.form["content1"]
          Content2=request.form["content2"]
          Slug=request.form["slug"]
          if post_id=='0':
               post=Post(title=Title,subtitle=Subtitle,location=Location,author=Author,date_posted=Date,image=Image_url,content_1=Content1,content_2=Content2,slug=Slug)
               db.session.add(post)
               db.session.commit()
               return redirect(url_for('dashboard'))
          else:
               post=Post.query.filter_by(post_id=post_id).first()
               post.title=Title
               post.subtitle=Subtitle
               post.location=Location
               post.author=Author
               post.date_posted=Date
               post.image=Image_url
               post.content_1=Content1
               post.content_2=Content2
               post.slug=Slug
               db.session.commit()
               return redirect(url_for('dashboard'))
     post=Post.query.filter_by(post_id=post_id).first()
     
     return render_template("admin/edit_post.html",param=param,post=post,post_id=post_id)
@app.route("/delete/<string:post_id>",methods=["GET","POST"])
def delete(post_id):
    post=Post.query.filter_by(post_id=post_id).first() 
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('dashboard'))
@app.route("/signup",methods=["GET","POST"])
def sign_up():
     if(request.method=="POST"):
          name=request.form.get('name')
          email=request.form.get('email')
          username=request.form.get('username')
          password=request.form.get('password')
          Email=Users.query.filter_by(email=email).first()
          if Email:
               flash("Email address already exists.")
               return redirect(url_for("sign_up"))
          new_user=Users(name=name,email=email,username=username,password=password)
          db.session.add(new_user)
          db.session.commit()
     return render_template("sign_up.html",param=param)
@app.route('/logout')

def logout():
     logout_user()
     return redirect(url_for('login'))
if __name__=='__main__':
    with app.app_context():
        db.create_all()
        app.run()