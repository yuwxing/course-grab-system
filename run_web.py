#!/usr/bin/env python3
"""多智能体协同教学系统 - Web服务入口"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from teaching_system.web import create_app

if __name__ == '__main__':
    print("=" * 60)
    print("多智能体协同英语教学系统")
    print("=" * 60)
    print("访问地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
