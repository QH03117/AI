# Web 前端开发工程师 · 核心技术栈

> 岗位代码：`web_frontend`。本文件梳理该岗位面试需掌握的技术栈分层，供 RAG 检索与复习使用。

## 一、语言基础

- **HTML**：语义化标签、表单、DOM 结构、可访问性基础。
- **CSS**：盒模型、Flex/Grid 布局、定位方式（relative/absolute/fixed/sticky）、浮动与清除、响应式单位（rem/vw/百分比）、层叠优先级、动画与过渡。
- **JavaScript（ES6+）**：变量与作用域、闭包、原型链、继承、事件循环、异步（Promise/async-await）、解构/展开/箭头函数/模块化、常用数组与对象方法。
- **TypeScript**：类型注解、接口/类型别名、泛型基础（按项目要求掌握）。

## 二、前端框架

- **Vue 3**：组合式 API、响应式原理（Proxy）、生命周期、计算属性/侦听、组件通信、Pinia 状态管理、Vue Router。
- **React（了解）**：组件与 JSX、状态与 Props、虚拟 DOM、Hooks、React Router。
- **UI 与可视化**：组件库（Element/Ant Design 等）、ECharts 图表接入、自适应与销毁封装。
- **权限与路由**：登录态与 token、路由守卫、角色/按钮级权限、动态路由。

## 三、工程与数据交互

- **构建工具**：Vite / Webpack 打包、路由懒加载、环境变量、代理配置。
- **请求与状态**：Axios 封装、拦截器、错误处理；状态管理（Pinia/Redux）；前端路由。
- **工程规范**：目录与组件拆分、ESLint/Prettier、Git 协作。

## 四、浏览器与 Web 基础

- **DOM/BOM**：节点操作、事件绑定与委托、事件冒泡/捕获。
- **浏览器原理**：渲染管线、重排重绘、回流与合成、回流触发条件。
- **网络与缓存**：跨域与同源策略、CORS/代理、HTTP 缓存（强缓存/协商缓存）、状态码；浏览器存储（Cookie/localStorage/sessionStorage/IndexedDB）。
- **类型判断**：typeof、instanceof、Object.prototype.toString 的区别与边界。

## 五、性能、兼容与体验

- **性能优化**：资源压缩、路由/图片懒加载、CDN、缓存策略、长列表虚拟滚动、减少不必要渲染。
- **兼容性**：主流浏览器与机型适配、CSS 前缀降级、视口设置、弹性布局。
- **体验细节**：加载/异常/空状态、表单校验、防重复提交、交互反馈。
