/**
 * 格式化函数
 */

/**
 * 格式化时间
 * @param {Date|String|Number} date 日期
 * @param {String} format 格式，默认 'YYYY-MM-DD HH:mm:ss'
 */
export const formatDate = (date, format = 'YYYY-MM-DD HH:mm:ss') => {
  if (!date) return ''
  
  const d = new Date(date)
  if (isNaN(d.getTime())) return ''
  
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  const seconds = String(d.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化相对时间
 * @param {Date|String|Number} date 日期
 */
export const formatRelativeTime = (date) => {
  if (!date) return ''
  
  const d = new Date(date)
  if (isNaN(d.getTime())) return ''
  
  const now = new Date()
  const diff = now - d
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)
  
  if (days > 0) {
    return `${days}天前`
  } else if (hours > 0) {
    return `${hours}小时前`
  } else if (minutes > 0) {
    return `${minutes}分钟前`
  } else {
    return '刚刚'
  }
}

/**
 * 格式化时长（秒转时分秒）
 * @param {Number} seconds 秒数
 */
export const formatDuration = (seconds) => {
  if (!seconds && seconds !== 0) return '00:00'
  
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  
  if (h > 0) {
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  } else {
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  }
}

/**
 * 格式化数字（添加千分位）
 * @param {Number} num 数字
 */
export const formatNumber = (num) => {
  if (num === null || num === undefined) return '0'
  return String(num).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/**
 * 格式化文件大小
 * @param {Number} bytes 字节数
 */
export const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`
}

/**
 * 格式化百分比
 * @param {Number} num 数字
 * @param {Number} total 总数
 * @param {Number} decimals 小数位数，默认 0
 */
export const formatPercent = (num, total, decimals = 0) => {
  if (!total || total === 0) return '0%'
  return `${((num / total) * 100).toFixed(decimals)}%`
}

/**
 * 格式化手机号（中间4位隐藏）
 * @param {String} phone 手机号
 */
export const formatPhone = (phone) => {
  if (!phone) return ''
  if (phone.length !== 11) return phone
  return `${phone.slice(0, 3)}****${phone.slice(7)}`
}

