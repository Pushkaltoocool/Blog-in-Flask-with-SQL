from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, URLField, DateField
from wtforms.validators import DataRequired, URL
from flask_ckeditor import CKEditor, CKEditorField
from datetime import date


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)
CKEditor(app)
# CREATE DATABASE
class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///posts.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# CONFIGURE TABLE
class BlogPost(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    subtitle: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[str] = mapped_column(String(250), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)

#Make FLASK WTform
class BlogPostForm(FlaskForm):
    title   = StringField('Blog Post Title', validators=[DataRequired()])
    subtitle= StringField('Subtitle', validators=[DataRequired()])
    author  = StringField("Author's Name", validators=[DataRequired()])
    img_url = URLField("Background Image URL", validators=[DataRequired(), URL()])
    body    = CKEditorField("Blog Content", validators=[DataRequired()])
    submit  = SubmitField("Publish")

with app.app_context():
    db.create_all()


@app.route('/')
def get_all_posts():
    # TODO: Query the database for all the posts. Convert the data to a python list.
    all_posts = BlogPost.query.all()
    posts = []
    for post in all_posts:
        posts.append({
            'id': post.id,
            'title': post.title,
            'subtitle': post.subtitle,
            'date': post.date,
            'body': post.body,
            'author': post.author,
            'img_url': post.img_url
        })
    return render_template("index.html", all_posts=posts)

# TODO: Add a route so that you can click on individual posts.
@app.route('/post/<int:post_id>')
def show_post(post_id):
    # Retrieve a BlogPost from the database based on the post_id
    requested_post = BlogPost.query.get_or_404(post_id)
    print(requested_post)
    return render_template("post.html", post=requested_post)

# TODO: add_new_post() to create a new blog post
@app.route("/new-post", methods=["GET", "POST"])
def add_new_post():
    form = BlogPostForm()
    if form.validate_on_submit():
        # TODO: save to DB
        title = form.title.data
        subtitle = form.subtitle.data
        date_to_save = date.today()
        body = form.body.data
        author = form.author.data
        img_url = form.img_url.data
        new_post = BlogPost(title=title, subtitle=subtitle, date=date_to_save, body=body, author=author, img_url=img_url)
        print(form.data)  # quick sanity check in console
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("get_all_posts"))  
    return render_template("make-post.html", form=form)
# TODO: edit_post() to change an existing blog post
@app.route("/edit-post/<post_id>", methods=["GET", "POST", "PATCH"])
def edit_post(post_id):
    post_to_edit = BlogPost.query.filter_by(id=post_id).first()
    form = BlogPostForm(obj=post_to_edit)
    if form.validate_on_submit():
        form.populate_obj(post_to_edit)     # update fields from form
        db.session.commit()
        return redirect(url_for("show_post", post_id=post_id))
    return render_template("make-post.html", form=form)

# TODO: delete_post() to remove a blog post from the database
@app.route("/delete/<post_id>")
def delete_post(post_id):
    post_to_delete = BlogPost.query.filter_by(id=post_id).first()
    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for("get_all_posts"))

# Below is the code from previous lessons. No changes needed.
@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=True, port=5003)
