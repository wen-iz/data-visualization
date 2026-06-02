# -*- coding: utf-8 -*-
"""
    AI 对话记录接口模块
    提供对话历史的增删查改 API，按用户 ID 隔离数据
    每个用户可以拥有多个独立的对话会话
"""
from flask import jsonify, request
from routes import conv_bp
from database import (
    save_conversation_message,
    get_user_conversations,
    get_conversation_messages,
    delete_conversation
)


@conv_bp.route('/conversations', methods=['GET'])
def list_conversations():
    """
        获取当前用户的所有对话会话列表
        需要登录后调用，通过 URL 参数传递用户ID
        请求参数：
            userId (int): 用户ID
        返回：
            按时间降序的会话列表，每个会话包含标题（第一条用户消息）
        URL: /api/conv/conversations
    """
    user_id = request.args.get('userId', type=int)
    if not user_id:
        return jsonify({
            'code': 400,
            'message': '缺少用户ID参数',
            'data': None
        }), 400

    conversations = get_user_conversations(user_id)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': conversations
    })


@conv_bp.route('/conversations/<conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """
        获取指定会话的全部对话消息
        请求参数：
            userId (int): 用户ID（query参数）
        路径参数：
            conversation_id (str): 会话ID
        URL: /api/conv/conversations/{conversation_id}
    """
    user_id = request.args.get('userId', type=int)
    if not user_id:
        return jsonify({
            'code': 400,
            'message': '缺少用户ID参数',
            'data': None
        }), 400

    messages = get_conversation_messages(user_id, conversation_id)

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': {
            'conversation_id': conversation_id,
            'messages': messages
        }
    })


@conv_bp.route('/conversations/<conversation_id>/messages', methods=['POST'])
def save_message(conversation_id):
    """
        保存一条对话消息到指定会话
        请求方式: POST
        请求体 (JSON):
            userId (int): 用户ID
            role (str): 消息角色（user/assistant）
            content (str): 消息内容
            chartConfig (object|null): 图表配置（可选，仅AI回复）
            tokenUsage (object|null): Token使用量（可选，仅AI回复）
        成功响应:
            code: 200, message: "消息保存成功", data: { id: 记录ID }
        URL: /api/conv/conversations/{conversation_id}/messages
    """
    try:
        body = request.get_json(force=True, silent=True)
        if not body:
            return jsonify({
                'code': 400,
                'message': '请求体不能为空',
                'data': None
            }), 400

        user_id = body.get('userId')
        role = body.get('role')
        content = body.get('content', '')
        chart_config = body.get('chartConfig')
        token_usage = body.get('tokenUsage')

        if not user_id or not role:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数（userId, role）',
                'data': None
            }), 400

        row_count = save_conversation_message(
            user_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content,
            chart_config=chart_config,
            token_usage=token_usage
        )

        return jsonify({
            'code': 200,
            'message': '消息保存成功',
            'data': {'affected': row_count}
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'保存失败: {str(e)}',
            'data': None
        }), 500


@conv_bp.route('/conversations/<conversation_id>', methods=['DELETE'])
def remove_conversation(conversation_id):
    """
        删除指定会话的全部对话消息
        请求参数：
            userId (int): 用户ID（query参数）
        路径参数：
            conversation_id (str): 会话ID
        URL: /api/conv/conversations/{conversation_id}
    """
    user_id = request.args.get('userId', type=int)
    if not user_id:
        return jsonify({
            'code': 400,
            'message': '缺少用户ID参数',
            'data': None
        }), 400

    deleted_count = delete_conversation(user_id, conversation_id)

    return jsonify({
        'code': 200,
        'message': f'成功删除 {deleted_count} 条消息',
        'data': {'deleted_count': deleted_count}
    })
