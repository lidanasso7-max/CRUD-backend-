from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy 

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Todo(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(255), default="pending")


    def __repr__(self):

        return f"""* the repr function *
                  name : {self.id} 
                  title : {self.title} 
                  statue : {self.status}"""

with app.app_context():
    db.create_all()


@app.route('/home', methods=['GET']) 
def get():

    all_todos=Todo.query.all()

    if not all_todos :
        return jsonify({"ERROR": "what you want not exist"}), 404
    
    output=[]

    for i in all_todos:
        todo_data={"id":i.id , "title" :i.title , "status" : i.status} 
        output.append(todo_data)

    return jsonify(output) , 200


@app.route('/update/<int:todo_id>' , methods=['PUT']) 
def put(todo_id):

    todo=Todo.query.get(todo_id)

    if not todo:

        return jsonify({"ERROR: the id you sent not exist "}) , 404
    
    data=request.get_json()
    if 'title' in data:
        todo.title=data.get('title')
    if 'status' in data : 
        todo.status=data.get('status')

    db.session.commit()

    return jsonify({
        "message": "updated successfully", 
        "updated_todo": {"id": todo.id, "title": todo.title, "status": todo.status}
    }), 200
    

@app.route('/signup' , methods=['POST']) 
def post():

    data=request.get_json()

    input_title=data.get('title')

    existing_todo=Todo.query.filter_by(title=input_title).first()

    if existing_todo:
        return jsonify({"EROR : that title exist befor"}) , 400
    
    new_todo=Todo(title=input_title)

    db.session.add(new_todo)
    db.session.commit()

    return jsonify({"message": "to do added successfully"}) ,201

@app.route('/delete/<int:todo_id>' , methods=['DELETE']) 
def delete(todo_id):

    todo=Todo.query.get(todo_id)

    if not todo:

        return jsonify({"message:the id you want to delete dosen't exist"}) , 404
    
    db.session.delete(todo)

    db.session.commit()

    return jsonify({"message": "deleted successfully"}), 200

if __name__ == '__main__':

    app.run(debug=True)