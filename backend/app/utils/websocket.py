from flask import request
from flask_socketio import emit, join_room, leave_room
from app import socketio
from app.models import Task
from app import db

connected_users = {}

@socketio.on('connect', namespace='/ws')
def handle_connect():
    print(f'Client connected: {request.sid}')

@socketio.on('disconnect', namespace='/ws')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')
    if request.sid in connected_users:
        del connected_users[request.sid]

@socketio.on('join', namespace='/ws')
def handle_join(data):
    task_id = data.get('taskId')
    if task_id:
        join_room(task_id)
        connected_users[request.sid] = task_id
        emit('joined', {'taskId': task_id})
        print(f'Client {request.sid} joined room {task_id}')

@socketio.on('leave', namespace='/ws')
def handle_leave(data):
    task_id = data.get('taskId')
    if task_id and task_id in connected_users:
        leave_room(task_id)
        del connected_users[request.sid]
        emit('left', {'taskId': task_id})

@socketio.on('ping', namespace='/ws')
def handle_ping():
    emit('pong')
