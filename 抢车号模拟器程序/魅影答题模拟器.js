const FSC_GROUPS = ["电气", "车架", "底盘", "空套", "动态项目", "赛车设计与商业报告"];

class AnswerSimulator {
    constructor() {
        this.questionGroups = [];
        this.currentGroup = null;
        this.userAnswers = {};
        this.startTime = null;
        this.timer = null;
        this.quizMode = false;
        this.isWaitMode = false;
        this.waitTimer = null;
        this.bankPapers = [];
        this.currentBankPaper = null;
        this.bankAnswers = {};
        this.bankTimer = null;
        this.bankStartTime = null;
        this.bankSubmitted = false;
        this.history = [];
        this.selectedGroups = [];
        this.quizMode = 'train';
        this.rushLog = [];
        this.rushCleared = false;
        this.rushClear = null;
        this.recentDrawnIds = [];
        this.cooldown = 0;
        this.cooldownTimer = null;
        
        this.init();
    }

    init() {
        this.loadGroups();
        this.loadBank();
        this.loadHistory();
        this.bindEvents();
        this.showToast('答题模拟器已启动', 'success');
        this.checkTestPreview();
        
        // 页面卸载时清理临时数据
        window.addEventListener('beforeunload', () => {
            this.cleanupTempData();
        });
    }

    bindEvents() {
        // 键盘事件处理
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.quizMode) {
                this.exitQuiz();
            }
        });
    }

    // 页面切换
    showSection(sectionId) {
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(sectionId).classList.add('active');
        
        // 根据不同页面刷新内容
        switch(sectionId) {
            case 'groupManagement':
                this.refreshGroupList();
                break;
            case 'quizSelection':
                this.refreshQuizGroups();
                break;
        }
    }

    // ==================== 题目组管理功能 ====================
    
    // 生成题目
    generateQuestions() {
        const groupName = document.getElementById('groupName').value.trim();
        const questionCount = parseInt(document.getElementById('questionCount').value);
        
        if (!groupName) {
            this.showToast('请输入题目组名称', 'error');
            return;
        }
        
        if (!questionCount || questionCount < 1 || questionCount > 50) {
            this.showToast('请输入有效的题目数量（1-50）', 'error');
            return;
        }
        
        const questionsContainer = document.getElementById('questionsContainer');
        questionsContainer.innerHTML = '';
        
        for (let i = 1; i <= questionCount; i++) {
            const questionDiv = this.createQuestionItem(i);
            questionsContainer.appendChild(questionDiv);
        }
        
        document.getElementById('setupActions').style.display = 'block';
        this.showToast(`已生成 ${questionCount} 道题目`, 'success');
    }
    
    // 创建题目项
    createQuestionItem(questionNumber) {
        const questionDiv = document.createElement('div');
        questionDiv.className = 'question-item';
        questionDiv.innerHTML = `
            <div class="question-header">
                <div class="question-number">${questionNumber}</div>
                <div class="question-title">题目 ${questionNumber}</div>
            </div>
            <div class="options-grid">
                <div class="option-item" onclick="toggleOption(this, ${questionNumber}, 'A')">
                    <input type="checkbox" class="option-checkbox" id="q${questionNumber}_A">
                    <label class="option-label" for="q${questionNumber}_A">A. 选项A</label>
                </div>
                <div class="option-item" onclick="toggleOption(this, ${questionNumber}, 'B')">
                    <input type="checkbox" class="option-checkbox" id="q${questionNumber}_B">
                    <label class="option-label" for="q${questionNumber}_B">B. 选项B</label>
                </div>
                <div class="option-item" onclick="toggleOption(this, ${questionNumber}, 'C')">
                    <input type="checkbox" class="option-checkbox" id="q${questionNumber}_C">
                    <label class="option-label" for="q${questionNumber}_C">C. 选项C</label>
                </div>
                <div class="option-item" onclick="toggleOption(this, ${questionNumber}, 'D')">
                    <input type="checkbox" class="option-checkbox" id="q${questionNumber}_D">
                    <label class="option-label" for="q${questionNumber}_D">D. 选项D</label>
                </div>
            </div>
        `;
        return questionDiv;
    }
    
    // 保存题目组（临时保存）
    saveQuestionGroup() {
        const groupName = document.getElementById('groupName').value.trim();
        const questionCount = parseInt(document.getElementById('questionCount').value);
        
        if (!groupName) {
            this.showToast('请输入题目组名称', 'error');
            return;
        }
        
        const questions = [];
        for (let i = 1; i <= questionCount; i++) {
            const selectedOptions = [];
            ['A', 'B', 'C', 'D'].forEach(option => {
                const checkbox = document.getElementById(`q${i}_${option}`);
                if (checkbox.checked) {
                    selectedOptions.push(option);
                }
            });
            
            questions.push({
                questionNumber: i,
                correctAnswers: selectedOptions
            });
        }
        
        // 检查是否有题目未设置答案
        const unansweredQuestions = questions.filter(q => q.correctAnswers.length === 0);
        if (unansweredQuestions.length > 0) {
            this.showToast(`还有 ${unansweredQuestions.length} 道题目未设置答案`, 'error');
            return;
        }
        
        const questionGroup = {
            id: Date.now().toString(),
            name: groupName,
            questions: questions,
            createdAt: new Date().toISOString(),
            questionCount: questionCount
        };
        
        this.questionGroups.push(questionGroup);
        this.saveGroups();
        
        this.showToast(`题目组 "${groupName}" 已保存`, 'success');
        this.resetSetup();
        this.showSection('groupManagement');
    }
    
    // 重置设置
    resetSetup() {
        document.getElementById('groupName').value = '';
        document.getElementById('questionCount').value = '';
        document.getElementById('questionsContainer').innerHTML = '';
        document.getElementById('setupActions').style.display = 'none';
    }
    
    // 删除题目组
    deleteGroup(groupId) {
        if (confirm('确定要删除这个题目组吗？')) {
            this.questionGroups = this.questionGroups.filter(g => g.id !== groupId);
            this.saveGroups();
            this.refreshGroupList();
            this.showToast('题目组已删除', 'success');
        }
    }

    // 刷新题目组列表
    refreshGroupList() {
        const groupList = document.getElementById('groupList');
        
        if (this.questionGroups.length === 0) {
            groupList.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">暂无题目组</p>';
            return;
        }
        
        groupList.innerHTML = this.questionGroups.map(group => `
            <div class="group-card">
                <div class="group-header">
                    <div class="group-name">${group.name}</div>
                    <div class="group-actions">
                        <button class="btn btn-primary" onclick="app.startQuizFromGroup('${group.id}')">开始答题</button>
                        <button class="btn btn-danger" onclick="app.deleteGroup('${group.id}')">删除</button>
                    </div>
                </div>
                <div class="group-stats">
                    <div class="stat-item">
                        <div class="stat-number">${group.questionCount}</div>
                        <div class="stat-label">题目数量</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${new Date(group.createdAt).toLocaleDateString()}</div>
                        <div class="stat-label">创建日期</div>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    // 刷新答题可用题目组列表
    refreshQuizGroups() {
        const availableGroups = document.getElementById('availableGroups');
        
        if (this.questionGroups.length === 0) {
            availableGroups.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">暂无可用的题目组</p>';
            return;
        }
        
        availableGroups.innerHTML = this.questionGroups.map(group => `
            <div class="group-card">
                <div class="group-header">
                    <div class="group-name">${group.name}</div>
                    <button class="btn btn-success" onclick="app.selectGroupForQuiz('${group.id}')">选择此组</button>
                </div>
                <div class="group-stats">
                    <div class="stat-item">
                        <div class="stat-number">${group.questionCount}</div>
                        <div class="stat-label">题目数量</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${new Date(group.createdAt).toLocaleDateString()}</div>
                        <div class="stat-label">创建日期</div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    // ==================== 答题模式控制 ====================
    
    // 从题目组开始答题
    startQuizFromGroup(groupId) {
        this.selectGroupForQuiz(groupId);
        this.startQuiz();
    }
    
    // 选择题目组进行答题
    selectGroupForQuiz(groupId) {
        const group = this.questionGroups.find(g => g.id === groupId);
        if (!group) {
            this.showToast('题目组不存在', 'error');
            return;
        }
        
        this.currentGroup = group;
        this.showToast(`已选择题目组: ${group.name}`, 'success');
        this.showSection('quizSelection');
    }
    
    // 开始答题
    startQuiz() {
        if (!this.currentGroup) {
            this.showToast('请先选择题目组', 'error');
            return;
        }
        
        this.quizMode = true;
        this.userAnswers = {};
        this.startTime = Date.now();
        this.isWaitMode = false;
        
        this.displayQuizQuestions();
        this.startTimer();
        
        document.getElementById('quizTitle').textContent = `答题模式 - ${this.currentGroup.name}`;
        document.getElementById('groupInfo').textContent = `${this.currentGroup.questionCount} 道题目`;
        this.showSection('quizMode');
        
        this.showToast('答题已开始', 'success');
    }
    
    // 显示答题题目
    displayQuizQuestions() {
        const quizQuestions = document.getElementById('quizQuestions');
        
        quizQuestions.innerHTML = this.currentGroup.questions.map(question => `
            <div class="quiz-question">
                <div class="quiz-question-header">
                    <div class="quiz-question-number">${question.questionNumber}</div>
                    <div class="quiz-question-title">题目 ${question.questionNumber}</div>
                </div>
                <div class="quiz-options">
                    <div class="quiz-option" onclick="toggleQuizOption(this, ${question.questionNumber}, 'A')">
                        <input type="checkbox" id="quiz_q${question.questionNumber}_A">
                        <label class="quiz-option-label" for="quiz_q${question.questionNumber}_A">A. 选项A</label>
                    </div>
                    <div class="quiz-option" onclick="toggleQuizOption(this, ${question.questionNumber}, 'B')">
                        <input type="checkbox" id="quiz_q${question.questionNumber}_B">
                        <label class="quiz-option-label" for="quiz_q${question.questionNumber}_B">B. 选项B</label>
                    </div>
                    <div class="quiz-option" onclick="toggleQuizOption(this, ${question.questionNumber}, 'C')">
                        <input type="checkbox" id="quiz_q${question.questionNumber}_C">
                        <label class="quiz-option-label" for="quiz_q${question.questionNumber}_C">C. 选项C</label>
                    </div>
                    <div class="quiz-option" onclick="toggleQuizOption(this, ${question.questionNumber}, 'D')">
                        <input type="checkbox" id="quiz_q${question.questionNumber}_D">
                        <label class="quiz-option-label" for="quiz_q${question.questionNumber}_D">D. 选项D</label>
                    </div>
                </div>
            </div>
        `).join('');
        
        document.getElementById('quizResult').style.display = 'none';
    }
    
    // 退出答题
    exitQuiz() {
        if (confirm('确定要退出答题吗？未提交的答案将丢失。')) {
            this.quizMode = false;
            this.currentGroup = null;
            this.userAnswers = {};
            this.stopTimer();
            this.showSection('mainMenu');
            this.showToast('已退出答题', 'info');
        }
    }
    
    // 重新开始答题
    startNewQuiz() {
        this.startQuiz();
    }

    // ==================== 答题辅助功能 ====================
    
    // 开始计时器
    startTimer() {
        this.timer = setInterval(() => {
            const elapsed = Date.now() - this.startTime;
            const minutes = Math.floor(elapsed / 60000);
            const seconds = Math.floor((elapsed % 60000) / 1000);
            document.getElementById('timer').textContent = `用时: ${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }, 1000);
    }
    
    // 停止计时器
    stopTimer() {
        if (this.timer) {
            clearInterval(this.timer);
            this.timer = null;
        }
    }
    
    // 提交答案
    submitQuiz() {
        if (this.isWaitMode) {
            this.showToast('请等待倒计时结束', 'error');
            return;
        }
        
        // 收集用户答案
        this.collectUserAnswers();
        
        // 计算准确率
        const result = this.calculateResult();
        
        // 只有在100%正确时才显示结果
        if (result.accuracy === 100) {
            this.displayPerfectResult(result);
            this.showToast('恭喜！全部答对！', 'success');
        } else {
            // 不是100%正确，启动等待模式，但不清空答题界面
            this.startWaitMode();
            this.showToast(`还有 ${result.totalQuestions - result.correctCount} 道题答错了，请继续努力！`, 'info');
        }
    }
    
    // 收集用户答案
    collectUserAnswers() {
        this.userAnswers = {};
        
        this.currentGroup.questions.forEach(question => {
            const selectedOptions = [];
            ['A', 'B', 'C', 'D'].forEach(option => {
                const checkbox = document.getElementById(`quiz_q${question.questionNumber}_${option}`);
                if (checkbox && checkbox.checked) {
                    selectedOptions.push(option);
                }
            });
            this.userAnswers[question.questionNumber] = selectedOptions;
        });
    }
    
    // 计算答题结果
    calculateResult() {
        let correctCount = 0;
        const errorDetails = [];
        
        this.currentGroup.questions.forEach(question => {
            const userAnswer = this.userAnswers[question.questionNumber] || [];
            const correctAnswer = question.correctAnswers;
            
            // 检查答案是否正确（数组内容完全一致）
            const isCorrect = this.arraysEqual(userAnswer.sort(), correctAnswer.sort());
            
            if (isCorrect) {
                correctCount++;
            } else {
                errorDetails.push({
                    questionNumber: question.questionNumber,
                    userAnswer: userAnswer,
                    correctAnswer: correctAnswer
                });
            }
        });
        
        const totalQuestions = this.currentGroup.questions.length;
        const accuracy = Math.round((correctCount / totalQuestions) * 100);
        
        const result = {
            correctCount,
            totalQuestions,
            accuracy,
            errorDetails,
            timeSpent: this.formatTime(Date.now() - this.startTime)
        };
        
        // 显示持久正确率模块
        this.showPersistentAccuracyDisplay(result);
        
        return result;
    }
    
    // 显示持久正确率模块（仅在提交后）
    showPersistentAccuracyDisplay(result) {
        const accuracyDisplay = document.getElementById('accuracyDisplay');
        if (!accuracyDisplay) return;
        
        // 更新所有显示元素
        const percentage = accuracyDisplay.querySelector('.accuracy-percentage');
        const correctCount = accuracyDisplay.querySelector('.correct-count');
        const totalCount = accuracyDisplay.querySelector('.total-count');
        
        if (percentage) {
            percentage.textContent = `${result.accuracy}%`;
        }
        if (correctCount) {
            correctCount.textContent = result.correctCount;
        }
        if (totalCount) {
            totalCount.textContent = result.totalQuestions;
        }
        
        // 更新详细统计信息
        let detailsElement = accuracyDisplay.querySelector('.accuracy-details');
        if (!detailsElement) {
            // 如果没有详细统计元素，创建一个
            detailsElement = document.createElement('div');
            detailsElement.className = 'accuracy-details';
            accuracyDisplay.querySelector('.accuracy-block').appendChild(detailsElement);
        }
        
        detailsElement.innerHTML = `
            <div class="stat-item">
                <span class="stat-label">总题数:</span> 
                <span class="stat-value">${result.totalQuestions}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">正确数:</span> 
                <span class="stat-value">${result.correctCount}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">错误数:</span> 
                <span class="stat-value">${result.totalQuestions - result.correctCount}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">用时:</span> 
                <span class="stat-value">${result.timeSpent}</span>
            </div>
        `;
        
        // 根据正确率设置颜色主题
        const accuracyBlock = accuracyDisplay.querySelector('.accuracy-block');
        if (accuracyBlock) {
            accuracyBlock.className = 'accuracy-block';
            if (result.accuracy === 100) {
                accuracyBlock.classList.add('perfect');
            } else if (result.accuracy >= 80) {
                accuracyBlock.classList.add('good');
            } else if (result.accuracy >= 60) {
                accuracyBlock.classList.add('fair');
            } else {
                accuracyBlock.classList.add('poor');
            }
        }
        
        // 显示正确率模块并保持显示
        accuracyDisplay.style.display = 'block';
        accuracyDisplay.classList.add('persistent');
    }
    

    
    // 数组比较
    arraysEqual(a, b) {
        if (a.length !== b.length) return false;
        for (let i = 0; i < a.length; i++) {
            if (a[i] !== b[i]) return false;
        }
        return true;
    }
    
    // 格式化时间
    formatTime(milliseconds) {
        const minutes = Math.floor(milliseconds / 60000);
        const seconds = Math.floor((milliseconds % 60000) / 1000);
        return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }
    
    // 显示完美答题结果（100%正确）
    displayPerfectResult(result) {
        const resultStats = document.getElementById('resultStats');
        const perfectMessage = document.getElementById('perfectMessage');
        
        resultStats.innerHTML = `
            <div class="stat-card">
                <h4>总题目数</h4>
                <div class="big-number">${result.totalQuestions}</div>
            </div>
            <div class="stat-card">
                <h4>答对题数</h4>
                <div class="big-number">${result.correctCount}</div>
            </div>
            <div class="stat-card">
                <h4>正确率</h4>
                <div class="big-number" style="color: #28a745;">${result.accuracy}%</div>
            </div>
            <div class="stat-card">
                <h4>用时</h4>
                <div class="big-number">${result.timeSpent}</div>
            </div>
        `;
        
        perfectMessage.style.display = 'block';
        document.getElementById('quizResult').style.display = 'block';
        
        // 停止计时器
        this.stopTimer();
    }
    
    // 启动等待模式（非阻塞）
    startWaitMode() {
        this.isWaitMode = true;
        let waitTime = 30;
        
        // 显示固定右侧倒计时器
        this.showFixedCountdown(waitTime);
        
        // 添加等待状态到答题区域
        const quizQuestions = document.getElementById('quizQuestions');
        if (quizQuestions) {
            quizQuestions.classList.add('waiting');
        }
        
        this.waitTimer = setInterval(() => {
            waitTime--;
            this.updateFixedCountdown(waitTime);
            
            if (waitTime <= 0) {
                this.stopWaitMode();
            }
        }, 1000);
    }
    
    // 显示固定右侧倒计时器
    showFixedCountdown(waitTime) {
        const fixedCountdown = document.getElementById('fixedCountdown');
        if (!fixedCountdown) return;
        
        // 显示倒计时器
        fixedCountdown.style.display = 'block';
        
        // 更新初始时间
        this.updateFixedCountdown(waitTime);
    }
    
    // 更新固定右侧倒计时器
    updateFixedCountdown(waitTime) {
        const countdownTime = document.querySelector('.countdown-time');
        const countdownStatus = document.querySelector('.countdown-status');
        const secondHand = document.querySelector('.second-hand');
        
        if (countdownTime) {
            countdownTime.textContent = waitTime;
        }
        
        if (countdownStatus) {
            if (waitTime <= 0) {
                countdownStatus.textContent = '完成！';
            } else {
                countdownStatus.textContent = '等待中...';
            }
        }
        
        // 更新秒针旋转角度
        if (secondHand) {
            const angle = (waitTime % 60) * 6; // 360度/60秒 = 6度/秒
            secondHand.style.transform = `translateX(-50%) rotate(${angle}deg)`;
        }
    }
    
    // 停止等待模式
    stopWaitMode() {
        this.isWaitMode = false;
        
        if (this.waitTimer) {
            clearInterval(this.waitTimer);
            this.waitTimer = null;
        }
        
        // 隐藏固定右侧倒计时器
        const fixedCountdown = document.getElementById('fixedCountdown');
        if (fixedCountdown) {
            fixedCountdown.style.display = 'none';
        }
        
        // 移除等待状态
        const quizQuestions = document.getElementById('quizQuestions');
        if (quizQuestions) {
            quizQuestions.classList.remove('waiting');
        }
        
        this.showToast('可以重新提交答案了', 'success');
    }
    
    // 清空答案
    clearAnswers() {
        if (confirm('确定要清空所有答案吗？')) {
            document.querySelectorAll('#quizQuestions input[type="checkbox"]').forEach(checkbox => {
                checkbox.checked = false;
            });
            
            // 清空所有选中状态的视觉效果
            document.querySelectorAll('.quiz-option.selected').forEach(option => {
                option.classList.remove('selected');
            });
            
            this.userAnswers = {};
            this.showToast('答案已清空', 'success');
        }
    }

    // ==================== 数据存储 ====================
    
    // 保存题目组到本地存储
    saveGroups() {
        localStorage.setItem('questionGroups', JSON.stringify(this.questionGroups));
    }
    
    // 从本地存储加载题目组
    loadGroups() {
        const stored = localStorage.getItem('questionGroups');
        if (stored) {
            this.questionGroups = JSON.parse(stored);
        }
    }
    
    // 清理临时数据（页面卸载时调用）
    cleanupTempData() {
        // 这里可以实现临时数据的清理逻辑
        // 根据需求，当前题目组是永久保存的，不需要清理
        console.log('清理临时数据');
    }

    // ==================== 真题题库 ====================

    loadBank() {
        this.bankPapers = (window.FSC_QUESTION_BANK && window.FSC_QUESTION_BANK.papers) || [];
        // 给每道题赋稳定唯一 id 与“内容指纹”，用于最近3次不重复去重
        this.bankPapers.forEach(p => {
            p.questions.forEach(q => {
                q._id = p.name + '::' + q.number;
                q._contentKey = this.contentKey(q);
            });
        });
    }

    // 题目内容指纹：题干 + 选项文本（去空白、排序），相同内容视为同一题
    contentKey(q) {
        const stem = (q.stem || '').replace(/\s+/g, '');
        const opts = (q.options || []).map(o => (o.text || '').replace(/\s+/g, '')).sort().join('|');
        return stem + '||' + opts;
    }

    escapeHtml(str) {
        if (str === null || str === undefined) return '';
        return String(str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    // 题干渲染：支持 Markdown 表格，并把填空下划线（____/＿）替换为带下划线的空格
    formatStem(str) {
        if (str == null) return '';
        const lines = String(str).split(/\r\n|\n|\r/);
        let html = '';
        let i = 0;
        while (i < lines.length) {
            const line = lines[i];
            if (/^\s*\|.*\|\s*$/.test(line)) {
                // 连续表格行合并为一个表格块
                const block = [];
                while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) {
                    block.push(lines[i]);
                    i++;
                }
                html += this.renderTable(block);
            } else {
                html += this.escapeHtml(line).replace(/_{2,}|＿{1,}/g, '<span class="q-blank"></span>');
                i++;
                if (i < lines.length) html += '<br>';
            }
        }
        return html;
    }

    // 把 Markdown 表格行块渲染为 <table>
    renderTable(rows) {
        const parsed = rows.map(r => {
            let s = r.trim();
            if (s.charAt(0) === '|') s = s.slice(1);
            if (s.charAt(s.length - 1) === '|') s = s.slice(0, -1);
            return s.split('|').map(c => c.trim());
        });
        const isSep = cells => cells.length > 0 && cells.every(c => /^:?-+:?$/.test(c));
        const body = parsed.filter((cells, idx) => !(idx === 1 && isSep(cells)));
        if (body.length === 0) return '';
        const head = body[0];
        let out = '<table class="q-table"><thead><tr>'
            + head.map(c => '<th>' + this.escapeHtml(c) + '</th>').join('')
            + '</tr></thead>';
        if (body.length > 1) {
            out += '<tbody>'
                + body.slice(1).map(r => '<tr>' + r.map(c => '<td>' + this.escapeHtml(c) + '</td>').join('') + '</tr>').join('')
                + '</tbody>';
        }
        return '<div class="q-table-wrap">' + out + '</table></div>';
    }

    showBankSelection() {
        this.showSection('bankSelection');
        this.renderBankPapers();
    }

    renderBankPapers() {
        const list = document.getElementById('bankPaperList');
        if (!list) return;
        if (!this.bankPapers || this.bankPapers.length === 0) {
            list.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">题库未加载（请确认题库.js文件与页面在同一目录）</p>';
            return;
        }
        list.innerHTML = this.bankPapers.map(p => `
            <div class="group-card">
                <div class="group-header">
                    <div class="group-name">${this.escapeHtml(p.name)}</div>
                    <button class="btn btn-success" onclick="app.startBankQuiz('${p.id}')">开始答题</button>
                </div>
                <div class="group-stats">
                    <div class="stat-item">
                        <div class="stat-number">${p.questions.length}</div>
                        <div class="stat-label">题目数量</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${p.questions.filter(q => q.type === 'multi').length}</div>
                        <div class="stat-label">多选题</div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    showBankBrowse() {
        this.showSection('bankBrowse');
        this.renderBankBrowseList();
    }

    renderBankBrowseList() {
        const list = document.getElementById('bankBrowseList');
        if (!list) return;
        if (!this.bankPapers || this.bankPapers.length === 0) {
            list.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">题库未加载（请确认题库.js文件与页面在同一目录）</p>';
            return;
        }
        list.innerHTML = this.bankPapers.map(p => `
            <div class="group-card">
                <div class="group-header">
                    <div class="group-name">${this.escapeHtml(p.name)}</div>
                    <button class="btn btn-primary" onclick="app.startBankStudy('${p.id}')">浏览题目</button>
                </div>
                <div class="group-stats">
                    <div class="stat-item">
                        <div class="stat-number">${p.questions.length}</div>
                        <div class="stat-label">题目数量</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${p.questions.filter(q => q.type === 'multi').length}</div>
                        <div class="stat-label">多选题</div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    startBankStudy(paperId) {
        const paper = this.bankPapers.find(p => p.id === paperId);
        if (!paper) {
            this.showToast('试卷不存在', 'error');
            return;
        }
        this.currentBankPaper = paper;
        document.getElementById('bankStudyTitle').textContent = `题目浏览 - ${paper.name}`;
        this.renderBankStudy();
        this.showSection('bankStudy');
    }

    renderBankStudy() {
        const container = document.getElementById('bankStudyQuestions');
        if (!container) return;
        container.innerHTML = this.currentBankPaper.questions.map((q, i) => `
            <div class="quiz-question">
                <div class="quiz-question-header">
                    <div class="quiz-question-number">${i + 1}</div>
                    <div class="quiz-question-title">
                        ${q.type === 'multi' ? '<span class="q-tag q-tag-multi">多选</span>' : '<span class="q-tag q-tag-single">单选</span>'}
                        <span>${this.formatStem(q.stem) || '(无题干)'}</span>
                    </div>
                </div>
                <div class="quiz-options">
                    ${q.options.map(o => {
                        const isAns = q.answer.includes(o.key);
                        return `
                            <div class="quiz-option study-option ${isAns ? 'opt-correct' : ''}">
                                <span class="opt-answer-mark">${isAns ? '✓' : ''}</span>
                                <label class="quiz-option-label">${o.key}. ${this.escapeHtml(o.text)}</label>
                            </div>`;
                    }).join('')}
                </div>
                <div class="q-result q-result-ok">正确答案：${q.answer.join('、')}</div>
            </div>
        `).join('');
    }

    startBankQuiz(paper) {
        if (!paper || !paper.questions || paper.questions.length === 0) {
            this.showToast('题目为空', 'error');
            return;
        }
        this.currentBankPaper = paper;
        this.bankAnswers = {};
        this.bankStartTime = Date.now();
        this.bankSubmitted = false;
        this.rushCleared = false;
        this.rushClear = null;
        if (this.quizMode === 'rush') {
            this.rushLog = [];
        }
        this.startBankTimer();
        this.stopCooldown();

        document.getElementById('bankQuizTitle').textContent = `真题答题 - ${paper.name}`;
        document.getElementById('bankInfo').textContent = `${paper.questions.length} 道题目`;
        document.getElementById('bankResult').style.display = 'none';
        const submitBtn = document.getElementById('bankSubmitBtn');
        if (submitBtn) submitBtn.style.display = '';
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'block';
        this.renderBankQuestions();
        this.showSection('bankQuiz');
        this.showToast(`已开始答题：${paper.name}`, 'success');
    }

    startTrainFlow() {
        this.quizMode = 'train';
        this.showGroupSelection();
    }

    startRushFlow() {
        this.quizMode = 'rush';
        this.rushLog = [];
        this.showGroupSelection();
    }

    showGroupSelection() {
        if (!this.selectedGroups || this.selectedGroups.length === 0) {
            this.selectedGroups = FSC_GROUPS.slice();
        }
        const title = document.getElementById('groupSelectionTitle');
        if (title) {
            title.textContent = this.quizMode === 'rush' ? '模拟抢车号 · 选择组别' : '模拟训练 · 选择组别';
        }
        this.renderGroupSelection();
        this.showSection('groupSelection');
    }

    // 从题目池随机抽取 count 道题；最近 3 次抽过的题目不重复（按内容判重）
    drawQuestions(pool, count) {
        const excluded = new Set();
        this.recentDrawnIds.forEach(ids => ids.forEach(id => excluded.add(id)));
        let candidates = pool.filter(q => !excluded.has(q._contentKey || q._id));
        if (candidates.length < count) {
            candidates = pool.slice(); // 新鲜题不足时放开
        }
        for (let i = candidates.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [candidates[i], candidates[j]] = [candidates[j], candidates[i]];
        }
        const selected = candidates.slice(0, Math.min(count, candidates.length));
        this.recentDrawnIds.push(selected.map(q => q._contentKey || q._id));
        if (this.recentDrawnIds.length > 3) this.recentDrawnIds.shift();
        return selected;
    }

    renderGroupSelection() {
        const box = document.getElementById('groupCheckboxes');
        if (!box) return;
        box.innerHTML = FSC_GROUPS.map(g => `
            <div class="group-checkbox ${this.selectedGroups.includes(g) ? 'checked' : ''}" onclick="app.toggleGroup('${g}')">
                <input type="checkbox" ${this.selectedGroups.includes(g) ? 'checked' : ''} tabindex="-1">
                <span>${g}</span>
            </div>
        `).join('');
        this.updateGroupCount();
    }

    toggleGroup(g) {
        const idx = this.selectedGroups.indexOf(g);
        if (idx >= 0) {
            this.selectedGroups.splice(idx, 1);
        } else {
            this.selectedGroups.push(g);
        }
        this.renderGroupSelection();
    }

    selectAllGroups() {
        this.selectedGroups = FSC_GROUPS.slice();
        this.renderGroupSelection();
    }

    clearAllGroups() {
        this.selectedGroups = [];
        this.renderGroupSelection();
    }

    getGroupPool() {
        const pool = [];
        this.bankPapers.forEach(p => p.questions.forEach(q => pool.push(q)));
        return this.filterByGroups(pool, this.selectedGroups);
    }

    filterByGroups(pool, selectedGroups) {
        return pool.filter(q => {
            const gs = q.groups || [];
            if (gs.length === 0) return true; // 未分类题目不限制
            return gs.every(g => selectedGroups.includes(g));
        });
    }

    updateGroupCount() {
        const el = document.getElementById('groupCountHint');
        if (!el) return;
        if (this.selectedGroups.length === 0) {
            el.textContent = '请至少选择一个组别';
            return;
        }
        const count = this.getGroupPool().length;
        el.textContent = `当前所选组别下共 ${count} 道题，每次随机抽 10 道`;
    }

    startGroupQuiz() {
        if (!this.selectedGroups || this.selectedGroups.length === 0) {
            this.showToast('请至少选择一个组别', 'error');
            return;
        }
        const pool = this.getGroupPool();
        if (pool.length === 0) {
            this.showToast('当前组别组合下没有题目', 'error');
            return;
        }
        const selected = this.drawQuestions(pool, 10);
        const groupName = this.selectedGroups.length === FSC_GROUPS.length
            ? '全部组别'
            : this.selectedGroups.join('、');
        const modeName = this.quizMode === 'rush' ? '模拟抢车号' : '模拟训练';
        this.startBankQuiz({
            id: this.quizMode,
            name: `${modeName}（${groupName}）`,
            questions: selected
        });
    }

    renderBankQuestions() {
        const container = document.getElementById('bankQuestions');
        if (!container) return;
        container.innerHTML = this.currentBankPaper.questions.map((q, i) => `
            <div class="quiz-question" id="bq_${i}">
                <div class="quiz-question-header">
                    <div class="quiz-question-number">${i + 1}</div>
                    <div class="quiz-question-title">
                        ${q.type === 'multi' ? '<span class="q-tag q-tag-multi">多选</span>' : '<span class="q-tag q-tag-single">单选</span>'}
                        <span>${this.formatStem(q.stem) || '(无题干)'}</span>
                    </div>
                </div>
                <div class="quiz-options">
                    ${q.options.map(o => `
                        <div class="quiz-option" onclick="toggleBankOption(${i}, '${o.key}')">
                            <input type="checkbox" id="bq_${i}_${o.key}">
                            <label class="quiz-option-label" for="bq_${i}_${o.key}">${o.key}. ${this.escapeHtml(o.text)}</label>
                        </div>
                    `).join('')}
                </div>
            </div>
        `).join('');
    }

    startBankTimer() {
        this.stopBankTimer();
        this.bankTimer = setInterval(() => {
            const elapsed = Date.now() - this.bankStartTime;
            const timeStr = this.formatTime(elapsed);
            const el = document.getElementById('bankTimer');
            if (el) el.textContent = `用时: ${timeStr}`;
            const side = document.getElementById('sideTimerTime');
            if (side) side.textContent = timeStr;
        }, 1000);
    }

    stopBankTimer() {
        if (this.bankTimer) {
            clearInterval(this.bankTimer);
            this.bankTimer = null;
        }
    }

    // ===== 提交冷却（模拟抢车号 30s）=====
    startCooldown(seconds = 30) {
        if (this.cooldownTimer) clearInterval(this.cooldownTimer);
        this.cooldown = seconds;
        this.updateCooldownUI();
        this.cooldownTimer = setInterval(() => {
            this.cooldown--;
            if (this.cooldown <= 0) {
                this.cooldown = 0;
                clearInterval(this.cooldownTimer);
                this.cooldownTimer = null;
            }
            this.updateCooldownUI();
        }, 1000);
    }

    stopCooldown() {
        if (this.cooldownTimer) {
            clearInterval(this.cooldownTimer);
            this.cooldownTimer = null;
        }
        this.cooldown = 0;
        this.updateCooldownUI();
    }

    updateCooldownUI() {
        const btn = document.getElementById('bankSubmitBtn');
        if (!btn) return;
        if (this.quizMode === 'rush' && this.rushCleared) {
            btn.disabled = true;
            btn.textContent = '已全部答对';
            btn.classList.add('btn-disabled');
            return;
        }
        if (this.cooldown > 0) {
            btn.disabled = true;
            btn.textContent = `冷却中 ${this.cooldown}s`;
            btn.classList.add('btn-disabled');
        } else {
            btn.disabled = false;
            btn.textContent = '提交答案';
            btn.classList.remove('btn-disabled');
        }
    }

    collectBankAnswers() {
        const paper = this.currentBankPaper;
        this.bankAnswers = {};
        paper.questions.forEach((q, i) => {
            const selected = [];
            q.options.forEach(o => {
                const cb = document.getElementById(`bq_${i}_${o.key}`);
                if (cb && cb.checked) selected.push(o.key);
            });
            this.bankAnswers[i] = selected;
        });
    }

    submitBankQuiz() {
        if (!this.currentBankPaper) return;
        if (this.bankSubmitted) {
            this.showToast('本次已结束，请重新开始', 'info');
            return;
        }
        if (this.quizMode === 'rush' && this.cooldown > 0) {
            this.showToast(`冷却中，${this.cooldown} 秒后可提交`, 'info');
            return;
        }
        if (this.quizMode === 'rush' && this.rushCleared) {
            this.showToast('已全部答对，请点击「结算查看车号」', 'info');
            return;
        }
        this.collectBankAnswers();
        const paper = this.currentBankPaper;
        let correctCount = 0;

        paper.questions.forEach((q, i) => {
            const user = (this.bankAnswers[i] || []).slice().sort();
            const correct = q.answer.slice().sort();
            if (JSON.stringify(user) === JSON.stringify(correct)) correctCount++;
        });

        const total = paper.questions.length;
        const accuracy = total === 0 ? 0 : Math.round((correctCount / total) * 100);
        const elapsedMs = Date.now() - this.bankStartTime;
        const timeSpent = this.formatTime(elapsedMs);

        // 保存历史记录
        this.history.push({
            paperName: paper.name,
            score: correctCount,
            total: total,
            accuracy: accuracy,
            timeSpent: timeSpent,
            date: new Date().toLocaleString('zh-CN', { hour12: false })
        });
        this.saveHistory();

        if (this.quizMode === 'rush') {
            // 模拟抢车号：可多次提交，不锁题、不停表、不显示答案
            this.rushLog.push({
                index: this.rushLog.length + 1,
                correct: correctCount,
                total: total,
                timeSpent: timeSpent,
                date: new Date().toLocaleString('zh-CN', { hour12: false })
            });
            if (total > 0 && correctCount === total) {
                // 全部答对：记录答对所有题目的总用时并计算车号，停表等待结算
                const car = this.calcCarNumber(elapsedMs);
                this.rushCleared = true;
                this.rushClear = {
                    elapsedMs: elapsedMs,
                    timeSpent: timeSpent,
                    carNumber: car.number,
                    overtime: car.overtime
                };
                this.stopBankTimer();
                this.stopCooldown();
                const timerEl = document.getElementById('bankTimer');
                if (timerEl) timerEl.textContent = `用时: ${timeSpent}`;
                const side = document.getElementById('sideTimerTime');
                if (side) side.textContent = timeSpent;
            }
            this.renderRushResult({ correctCount, total, accuracy, timeSpent });
            if (!this.rushCleared) {
                this.startCooldown(30);
            }
        } else {
            // 模拟训练：单次提交，锁定并显示答案
            this.bankSubmitted = true;
            this.stopBankTimer();
            this.markBankAnswers();
            this.renderBankResult({ correctCount, total, accuracy, timeSpent });
        }
        if (this.quizMode === 'rush' && this.rushCleared) {
            this.showToast('🎉 全部答对！点击「结算查看车号」', 'success');
        } else {
            this.showToast(`得分：${correctCount}/${total}（${accuracy}%）`, accuracy === 100 ? 'success' : 'info');
        }
    }

    // 根据答对所有题目的总用时（毫秒）计算车号
    // 0~2 分钟 → 13~30；2~3 分钟 → 31~40；3~5 分钟 → 41~60；
    // 5~10 分钟 → 61~70；10~15 分钟 → 71~99；15 分钟及以上 → 99 并提示「回家吧孩子~」
    calcCarNumber(elapsedMs) {
        const seconds = Math.max(0, elapsedMs) / 1000;
        const bands = [
            { start: 0, end: 120, min: 13, max: 30 },
            { start: 120, end: 180, min: 31, max: 40 },
            { start: 180, end: 300, min: 41, max: 60 },
            { start: 300, end: 600, min: 61, max: 70 },
            { start: 600, end: 900, min: 71, max: 99 }
        ];
        if (seconds >= 900) {
            return { number: 99, overtime: true };
        }
        for (const band of bands) {
            if (seconds >= band.start && seconds < band.end) {
                const ratio = (seconds - band.start) / (band.end - band.start);
                const number = band.min + Math.floor(ratio * (band.max - band.min + 1));
                return { number: Math.min(number, band.max), overtime: false };
            }
        }
        return { number: 99, overtime: true };
    }

    // 根据答对所有题目的总用时（毫秒）返回结算评语
    // ≤1 分钟：牛逼！；1~2 分钟：有点牛逼...；2~5 分钟：还行吧...；5~15 分钟：一般...
    // 15 分钟及以上由「回家吧孩子~」提示，不再显示评语
    calcTimeComment(elapsedMs) {
        const seconds = Math.max(0, elapsedMs) / 1000;
        if (seconds <= 60) return '牛逼！';
        if (seconds <= 120) return '有点牛逼...';
        if (seconds <= 300) return '还行吧...';
        if (seconds < 900) return '一般...';
        return '';
    }

    // 显示抢车号结算界面
    showRushSettlement() {
        if (!this.rushCleared || !this.rushClear) {
            this.showToast('全部答对后才能结算车号', 'error');
            return;
        }
        this.stopBankTimer();
        this.stopCooldown();
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'none';
        this.renderRushSettlement();
        this.showSection('rushSettlement');
    }

    renderRushSettlement() {
        const data = this.rushClear;
        if (!data) return;
        const carEl = document.getElementById('settlementCarNumber');
        if (carEl) carEl.textContent = `E${String(data.carNumber).padStart(2, '0')}`;
        const commentEl = document.getElementById('settlementComment');
        if (commentEl) {
            const comment = typeof data.elapsedMs === 'number' ? this.calcTimeComment(data.elapsedMs) : '';
            commentEl.textContent = comment;
            commentEl.classList.toggle('show', !!comment);
        }
        const homeMsg = document.getElementById('settlementHomeMsg');
        if (homeMsg) homeMsg.classList.toggle('show', !!data.overtime);
        const countEl = document.getElementById('settlementSubmitCount');
        if (countEl) countEl.textContent = `${this.rushLog.length} 次`;
        const accEl = document.getElementById('settlementAccuracies');
        if (accEl) {
            accEl.innerHTML = this.rushLog.length > 0
                ? this.rushLog.map((r, i) => {
                    const acc = r.total ? Math.round((r.correct / r.total) * 100) : 0;
                    return `<span class="settlement-accuracy-item">第${i + 1}次 ${acc}%</span>`;
                }).join('')
                : '—';
        }
        const timeEl = document.getElementById('settlementTotalTime');
        if (timeEl) timeEl.textContent = data.timeSpent;
    }

    // 从结算界面返回主菜单
    returnToMainMenu() {
        this.stopBankTimer();
        this.stopCooldown();
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'none';
        this.currentBankPaper = null;
        this.bankAnswers = {};
        this.bankSubmitted = false;
        this.showSection('mainMenu');
    }

    // ===== 结算界面快速测试（不答题）=====
    // 地址栏示例：答题模拟.html?test=settlement
    // 可选参数：seconds=秒数 / minutes=分钟数，submits=提交次数
    checkTestPreview() {
        let params;
        try {
            params = new URLSearchParams(window.location.search);
        } catch (e) {
            return;
        }
        if (params.get('test') !== 'settlement') return;
        let seconds = 125;
        if (params.has('minutes')) {
            seconds = parseFloat(params.get('minutes')) * 60;
        } else if (params.has('seconds')) {
            seconds = parseFloat(params.get('seconds'));
        }
        let submits = parseInt(params.get('submits'), 10);
        if (!Number.isFinite(submits) || submits < 1) submits = 3;
        this.previewSettlement(Number.isFinite(seconds) ? seconds : 125, submits);
    }

    // 直接预览结算界面（测试用，不写入历史记录）
    // totalSeconds：答对所有题目的总用时（秒）；submitCount：提交次数
    previewSettlement(totalSeconds = 125, submitCount = 3) {
        const seconds = Number(totalSeconds);
        const ms = Math.max(0, Number.isFinite(seconds) ? seconds : 125) * 1000;
        const count = Math.max(1, Math.floor(Number(submitCount) || 1));
        const car = this.calcCarNumber(ms);

        this.stopBankTimer();
        this.stopCooldown();
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'none';

        this.quizMode = 'rush';
        this.currentBankPaper = null;
        this.bankAnswers = {};
        this.bankSubmitted = false;
        this.rushCleared = true;
        this.rushClear = {
            elapsedMs: ms,
            timeSpent: this.formatTime(ms),
            carNumber: car.number,
            overtime: car.overtime
        };
        this.rushLog = [];
        const total = 10;
        for (let i = 0; i < count; i++) {
            const isLast = i === count - 1;
            const acc = isLast ? 100 : Math.min(90, 70 + i * 10);
            this.rushLog.push({
                index: i + 1,
                correct: Math.round(total * acc / 100),
                total: total,
                timeSpent: this.formatTime(Math.round(ms * (i + 1) / count)),
                date: new Date().toLocaleString('zh-CN', { hour12: false })
            });
        }
        this.renderRushSettlement();
        this.showSection('rushSettlement');
        this.showToast('结算界面测试模式（不记录成绩）', 'info');
    }

    markBankAnswers() {
        this.currentBankPaper.questions.forEach((q, i) => {
            const qEl = document.getElementById(`bq_${i}`);
            if (!qEl) return;
            const user = (this.bankAnswers[i] || []).slice().sort();
            const correct = q.answer.slice().sort();
            const isCorrect = JSON.stringify(user) === JSON.stringify(correct);

            q.options.forEach(o => {
                const cb = document.getElementById(`bq_${i}_${o.key}`);
                const optEl = cb ? cb.closest('.quiz-option') : null;
                if (!optEl) return;
                if (correct.includes(o.key)) optEl.classList.add('opt-correct');
                if (user.includes(o.key) && !correct.includes(o.key)) optEl.classList.add('opt-wrong');
                const input = optEl.querySelector('input[type="checkbox"]');
                if (input) input.disabled = true;
            });

            const resDiv = document.createElement('div');
            resDiv.className = 'q-result ' + (isCorrect ? 'q-result-ok' : 'q-result-bad');
            resDiv.innerHTML = `${isCorrect ? '✅ 正确' : '❌ 错误'}　你的答案：${user.length ? user.join('、') : '未作答'}　正确答案：${correct.join('、')}`;
            qEl.appendChild(resDiv);
        });
        const btn = document.getElementById('bankSubmitBtn');
        if (btn) btn.style.display = 'none';
    }

    // 仅锁定题目（禁用选择），不显示答案
    lockBankQuestions() {
        this.currentBankPaper.questions.forEach((q, i) => {
            q.options.forEach(o => {
                const cb = document.getElementById(`bq_${i}_${o.key}`);
                const optEl = cb ? cb.closest('.quiz-option') : null;
                if (!optEl) return;
                const input = optEl.querySelector('input[type="checkbox"]');
                if (input) input.disabled = true;
            });
        });
        const btn = document.getElementById('bankSubmitBtn');
        if (btn) btn.style.display = 'none';
    }

    // 模拟抢车号：显示所有题目答案（显示后本轮锁定）
    revealRushAnswers() {
        if (this.bankSubmitted) return;
        this.bankSubmitted = true;
        this.stopBankTimer();
        this.stopCooldown();
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'none';
        this.markBankAnswers();
        this.showToast('已显示所有题目答案', 'success');
    }

    renderRushResult(result) {
        const box = document.getElementById('bankResult');
        if (!box) return;
        const logHtml = this.rushLog.map(r => {
            const acc = r.total ? Math.round((r.correct / r.total) * 100) : 0;
            return `
                <div class="error-item" style="background:#f0f2ff; border-color:#c7cbff;">
                    <div class="error-question">第 ${r.index} 次提交</div>
                    <div class="error-details">答对 ${r.correct}/${r.total} 题（${acc}%） · 用时 ${r.timeSpent} · ${r.date}</div>
                </div>`;
        }).join('');
        box.innerHTML = `
            <h3>本次答对 ${result.correctCount}/${result.total} 题</h3>
            <div class="result-stats">
                <div class="stat-card"><h4>答对题数</h4><div class="big-number">${result.correctCount}</div></div>
                <div class="stat-card"><h4>正确率</h4><div class="big-number" style="color: ${result.accuracy === 100 ? '#28a745' : '#e74c3c'};">${result.accuracy}%</div></div>
                <div class="stat-card"><h4>用时</h4><div class="big-number">${result.timeSpent}</div></div>
            </div>
            <div class="result-actions">
                ${this.rushCleared ? '<button class="btn btn-settlement" onclick="app.showRushSettlement()">结算 · 查看车号</button>' : ''}
                <button class="btn btn-primary" onclick="app.revealRushAnswers()">显示所有题目答案</button>
                <button class="btn btn-secondary" onclick="app.startGroupQuiz()">再抽10题</button>
                <button class="btn btn-secondary" onclick="app.returnToMainMenu()">返回主菜单</button>
            </div>
            <div class="error-analysis" style="margin-top: 20px;">
                <h4 style="margin-bottom: 12px;">提交记录</h4>
                ${logHtml}
            </div>
        `;
        box.style.display = 'block';
        box.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    renderBankResult(result) {
        const box = document.getElementById('bankResult');
        if (!box) return;
        box.innerHTML = `
            <h3>${result.accuracy === 100 ? '🎉 全部答对！' : '答题完成'}</h3>
            <div class="result-stats">
                <div class="stat-card"><h4>总题目数</h4><div class="big-number">${result.total}</div></div>
                <div class="stat-card"><h4>答对题数</h4><div class="big-number">${result.correctCount}</div></div>
                <div class="stat-card"><h4>正确率</h4><div class="big-number" style="color: ${result.accuracy === 100 ? '#28a745' : '#e74c3c'};">${result.accuracy}%</div></div>
                <div class="stat-card"><h4>用时</h4><div class="big-number">${result.timeSpent}</div></div>
            </div>
            <div class="result-actions">
                <button class="btn btn-primary" onclick="app.startGroupQuiz()">再抽10题</button>
                <button class="btn btn-secondary" onclick="app.returnToMainMenu()">返回主菜单</button>
            </div>
        `;
        box.style.display = 'block';
        box.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    clearBankAnswers() {
        if (confirm('确定要清空所有答案吗？')) {
            document.querySelectorAll('#bankQuestions input[type="checkbox"]').forEach(cb => cb.checked = false);
            document.querySelectorAll('#bankQuestions .quiz-option.selected').forEach(el => el.classList.remove('selected'));
            this.bankAnswers = {};
            this.showToast('答案已清空', 'success');
        }
    }

    exitBankQuiz() {
        this.stopBankTimer();
        this.stopCooldown();
        const sideTimer = document.getElementById('sideTimer');
        if (sideTimer) sideTimer.style.display = 'none';
        this.currentBankPaper = null;
        this.bankAnswers = {};
        this.bankSubmitted = false;
        this.rushCleared = false;
        this.rushClear = null;
        this.showSection('mainMenu');
        this.showToast('已退出真题答题', 'info');
    }

    // ==================== 历史答题记录 ====================

    loadHistory() {
        try {
            const stored = localStorage.getItem('quizHistory');
            this.history = stored ? JSON.parse(stored) : [];
            if (!Array.isArray(this.history)) this.history = [];
        } catch (e) {
            this.history = [];
        }
    }

    saveHistory() {
        localStorage.setItem('quizHistory', JSON.stringify(this.history));
    }

    showHistory() {
        this.showSection('history');
        this.renderHistory();
    }

    renderHistory() {
        const list = document.getElementById('historyList');
        if (!list) return;
        if (this.history.length === 0) {
            list.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">暂无答题记录</p>';
            return;
        }
        list.innerHTML = this.history.slice().reverse().map(h => `
            <div class="group-card">
                <div class="group-header">
                    <div class="group-name">${this.escapeHtml(h.paperName)}</div>
                    <div class="stat-number" style="font-size:1.4em; color: ${h.accuracy === 100 ? '#28a745' : (h.accuracy >= 60 ? '#f39c12' : '#e74c3c')};">${h.accuracy}%</div>
                </div>
                <div class="group-stats">
                    <div class="stat-item">
                        <div class="stat-number">${h.score}/${h.total}</div>
                        <div class="stat-label">得分</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${h.timeSpent}</div>
                        <div class="stat-label">用时</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">${h.date}</div>
                        <div class="stat-label">答题时间</div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    clearHistory() {
        if (this.history.length === 0) {
            this.showToast('暂无记录', 'info');
            return;
        }
        if (confirm('确定要清空所有历史答题记录吗？')) {
            this.history = [];
            this.saveHistory();
            this.renderHistory();
            this.showToast('历史记录已清空', 'success');
        }
    }

    // ==================== 工具函数 ====================
    
    // 显示提示消息
    showToast(message, type = 'success') {
        const toast = document.getElementById('toast');
        const toastMessage = document.getElementById('toastMessage');
        
        toastMessage.textContent = message;
        toast.className = `toast ${type}`;
        toast.style.display = 'block';
        
        setTimeout(() => {
            toast.style.display = 'none';
        }, 3000);
    }
}

// ==================== 全局函数 ====================

// 页面切换
function showSection(sectionId) {
    app.showSection(sectionId);
}

// 题目设置时的选项切换
function toggleOption(element, questionNumber, option) {
    const checkbox = document.getElementById(`q${questionNumber}_${option}`);
    checkbox.checked = !checkbox.checked;
    element.classList.toggle('selected', checkbox.checked);
}

// 答题时的选项切换
function toggleQuizOption(element, questionNumber, option) {
    const checkbox = document.getElementById(`quiz_q${questionNumber}_${option}`);
    checkbox.checked = !checkbox.checked;
    element.classList.toggle('selected', checkbox.checked);
}

// 生成题目
function generateQuestions() {
    app.generateQuestions();
}

// 保存题目组
function saveQuestionGroup() {
    app.saveQuestionGroup();
}

// 重置设置
function resetSetup() {
    app.resetSetup();
}

// 开始答题
function startQuiz() {
    app.startQuiz();
}

// 退出答题
function exitQuiz() {
    app.exitQuiz();
}

// 提交答案
function submitQuiz() {
    app.submitQuiz();
}

// 清空答案
function clearAnswers() {
    app.clearAnswers();
}

// 重新开始答题
function startNewQuiz() {
    app.startNewQuiz();
}

// ==================== 真题题库全局函数 ====================

// 切换真题选项（单选为单选行为，多选为多选行为）
function toggleBankOption(index, key) {
    const paper = app.currentBankPaper;
    if (!paper) return;
    if (app.bankSubmitted) return; // 已提交，禁止修改
    const q = paper.questions[index];
    if (!q) return;
    const cb = document.getElementById(`bq_${index}_${key}`);
    if (!cb) return;

    if (q.type !== 'multi') {
        // 单选题：单选行为
        const container = document.getElementById(`bq_${index}`);
        if (container) {
            container.querySelectorAll('input[type="checkbox"]').forEach(c => c.checked = false);
            container.querySelectorAll('.quiz-option').forEach(o => o.classList.remove('selected'));
        }
        cb.checked = true;
        cb.closest('.quiz-option').classList.add('selected');
    } else {
        // 多选题：勾选/取消
        cb.checked = !cb.checked;
        cb.closest('.quiz-option').classList.toggle('selected', cb.checked);
    }
}

function submitBankQuiz() {
    app.submitBankQuiz();
}

function clearBankAnswers() {
    app.clearBankAnswers();
}

function exitBankQuiz() {
    app.exitBankQuiz();
}

// 初始化应用
const app = new AnswerSimulator();
