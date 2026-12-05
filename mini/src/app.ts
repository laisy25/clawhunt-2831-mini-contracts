App({
  globalData: { apiBase: 'https://mini.example.test', env: 'test' },
  onLaunch() {
    wx.setStorageSync('mini_api_base', this.globalData.apiBase);
  },
});
