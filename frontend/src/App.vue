<template>
  <router-view></router-view>
</template>

<style>
/* 彻底干掉 body 和 html 的外边距，去掉意外滚动条 */
body, html {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
</style>