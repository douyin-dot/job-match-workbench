import sqlite3
from datetime import datetime, timedelta

from .config import DB_PATH, ensure_data_dir


def now_text():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def today_text():
    return datetime.now().strftime('%Y-%m-%d')


class Database:
    def __init__(self, path=DB_PATH):
        ensure_data_dir()
        self.path = str(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute('PRAGMA foreign_keys = ON')
        self.init_schema()
        self.seed_if_empty()

    def init_schema(self):
        self.conn.executescript(
            '''
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_direction TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                title TEXT NOT NULL,
                location TEXT DEFAULT '',
                salary TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT '收藏',
                jd_text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS match_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id INTEGER NOT NULL,
                resume_id INTEGER NOT NULL,
                score INTEGER NOT NULL DEFAULT 0,
                summary TEXT NOT NULL DEFAULT '',
                strengths TEXT NOT NULL DEFAULT '[]',
                gaps TEXT NOT NULL DEFAULT '[]',
                suggestions TEXT NOT NULL DEFAULT '[]',
                interview_questions TEXT NOT NULL DEFAULT '[]',
                action_plan TEXT NOT NULL DEFAULT '[]',
                raw_response TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE,
                FOREIGN KEY(resume_id) REFERENCES resumes(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id INTEGER NOT NULL,
                applied_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT '已投递',
                channel TEXT DEFAULT '',
                next_action TEXT DEFAULT '',
                next_date TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
            CREATE INDEX IF NOT EXISTS idx_reports_job ON match_reports(job_id);
            CREATE INDEX IF NOT EXISTS idx_applications_next_date ON applications(next_date);
            '''
        )
        self.conn.commit()

    def seed_if_empty(self):
        count = self.conn.execute('SELECT COUNT(*) FROM resumes').fetchone()[0]
        if count:
            return
        ts = now_text()
        self.conn.execute(
            '''INSERT INTO resumes
               (name, target_direction, content, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?)''',
            (
                '数字经济分析方向简历',
                '数据运营 / 商业分析',
                '教育背景：数字经济专业本科，学习数据库、Python 数据分析、计量经济学、平台经济与供应链金融。\n'
                '项目经历：参与电商会员流失预测项目，使用逻辑回归完成数据清洗、特征编码、模型训练与结果解释；'
                '参与汽车供应链金融风控分析，整理企业财务与交易数据，撰写风险指标说明。\n'
                '技能：SQL Server、MySQL、Python、Excel、数据可视化，能够完成指标拆解和分析报告。',
                ts,
                ts,
            ),
        )
        self.conn.execute(
            '''INSERT INTO jobs
               (company, title, location, salary, status, jd_text, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                '示例科技有限公司',
                '数据运营分析实习生',
                '武汉',
                '150-200元/天',
                '收藏',
                '岗位职责：\n'
                '1. 负责业务数据提取、清洗和日常报表维护；\n'
                '2. 监控用户增长、转化和留存指标，输出异常分析；\n'
                '3. 与产品、运营协作，完成活动效果评估和优化建议。\n'
                '任职要求：\n'
                '1. 统计、经济、信息管理等相关专业；\n'
                '2. 熟悉 SQL 和 Excel，了解 Python 数据分析；\n'
                '3. 具备良好的业务理解、沟通能力和报告表达能力。',
                ts,
                ts,
            ),
        )
        self.conn.execute(
            '''INSERT INTO jobs
               (company, title, location, salary, status, jd_text, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                '示例金融服务公司',
                '供应链金融风控助理',
                '远程可选',
                '180元/天',
                '待投递',
                '岗位职责：协助整理供应链金融业务资料，分析企业交易、应收应付和风控指标，撰写风险提示。\n'
                '要求：经济、金融、数据相关专业；了解数据库和基础统计模型；有风控项目或数据分析报告经验优先。',
                ts,
                ts,
            ),
        )
        next_date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        self.conn.execute(
            '''INSERT INTO applications
               (job_id, applied_date, status, channel, next_action, next_date, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                1,
                today_text(),
                '已投递',
                '校园招聘邮箱',
                '准备 SQL 与会员留存分析面试题',
                next_date,
                '示例记录：投递后两天未收到回复可主动跟进。',
                ts,
                ts,
            ),
        )
        self.conn.commit()

    def close(self):
        self.conn.close()
