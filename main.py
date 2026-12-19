from datetime import datetime

from blog.comment import Comment
from blog.person.name import Name
from blog.person.person import Person
from blog.post import Post

author = Person(name=Name(first_name="Иван", last_name="Иванов"), registered_on=datetime.now())
post = Post(author=author, text="некоторый текст")
comment = Comment(author=author, post=post, text="Спасибо за публикацию!")

print(post)
print(comment)
