<template>
  <view class="library-page" :style="{ paddingTop: navBarHeight + 'px' }">
    <NavBar ref="navBarRef" title="试题卷库" :show-back="true"></NavBar>
    
    <view class="search-bar">
      <u-search
        v-model="keyword"
        placeholder="搜索试卷"
        :show-action="false"
        @search="handleSearch"
      ></u-search>
    </view>

    <view class="filter-bar">
      <view class="filter-item" @click="showSubjectFilter = true">
        <text>{{ selectedSubject || '全部学科' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showTypeFilter = true">
        <text>{{ selectedType || '全部类型' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
      <view class="filter-item" @click="showDifficultyFilter = true">
        <text>{{ selectedDifficulty || '全部难度' }}</text>
        <u-icon name="arrow-down" size="14"></u-icon>
      </view>
    </view>

    <scroll-view scroll-y class="paper-list" @scrolltolower="loadMore">
      <view v-for="(paper, index) in paperList" :key="index" class="paper-item" @click="goToPaper(paper)">
        <PaperCard :paper="paper"></PaperCard>
      </view>
      <u-loadmore :status="loadStatus" v-if="paperList.length > 0"></u-loadmore>
      <u-empty v-if="paperList.length === 0 && !loading" text="暂无试卷"></u-empty>
    </scroll-view>

    <u-action-sheet v-model="showSubjectFilter" :list="subjectList" @click="handleSubjectSelect"></u-action-sheet>
    <u-action-sheet v-model="showTypeFilter" :list="typeList" @click="handleTypeSelect"></u-action-sheet>
    <u-action-sheet v-model="showDifficultyFilter" :list="difficultyList" @click="handleDifficultySelect"></u-action-sheet>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import NavBar from '@/components/NavBar/NavBar.vue'
import PaperCard from '@/components/PaperCard/PaperCard.vue'
import { getPaperList } from '@/api/student'
import { useNavBarHeight } from '@/utils/useNavBarHeight'

const keyword = ref('')
const paperList = ref([])
const loading = ref(false)
const loadStatus = ref('loadmore')
const page = ref(1)
const pageSize = ref(10)
const selectedSubject = ref('')
const selectedType = ref('')
const selectedDifficulty = ref('')
const showSubjectFilter = ref(false)
const showTypeFilter = ref(false)
const showDifficultyFilter = ref(false)
const navBarRef = ref(null)
const { navBarHeight, updateNavBarHeight } = useNavBarHeight(navBarRef)

const subjectList = ref([
  { text: '全部学科', value: '' },
  { text: '数学', value: 'math' },
  { text: '英语', value: 'english' },
  { text: '物理', value: 'physics' }
])

const typeList = ref([
  { text: '全部类型', value: '' },
  { text: '考试', value: 'exam' },
  { text: '练习', value: 'practice' }
])

const difficultyList = ref([
  { text: '全部难度', value: '' },
  { text: '简单', value: 'easy' },
  { text: '中等', value: 'medium' },
  { text: '困难', value: 'hard' }
])

onMounted(async () => {
  await updateNavBarHeight()
  loadPapers()
})

const loadPapers = async (reset = false) => {
  if (loading.value) return
  
  if (reset) {
    page.value = 1
    paperList.value = []
  }
  
  loading.value = true
  loadStatus.value = 'loading'
  
  try {
    const res = await getPaperList({
      page: page.value,
      pageSize: pageSize.value,
      keyword: keyword.value,
      subject: selectedSubject.value,
      type: selectedType.value,
      difficulty: selectedDifficulty.value
    })
    
    if (reset) {
      paperList.value = res.list || []
    } else {
      paperList.value = [...paperList.value, ...(res.list || [])]
    }
    
    if (res.list && res.list.length < pageSize.value) {
      loadStatus.value = 'nomore'
    } else {
      loadStatus.value = 'loadmore'
      page.value++
    }
  } catch (error) {
    uni.showToast({ title: error.message || '加载失败', icon: 'none' })
    loadStatus.value = 'loadmore'
  } finally {
    loading.value = false
  }
}

const loadMore = () => {
  if (loadStatus.value === 'loadmore') {
    loadPapers()
  }
}

const handleSearch = () => {
  loadPapers(true)
}

const handleSubjectSelect = (item) => {
  selectedSubject.value = item.value
  showSubjectFilter.value = false
  loadPapers(true)
}

const handleTypeSelect = (item) => {
  selectedType.value = item.value
  showTypeFilter.value = false
  loadPapers(true)
}

const handleDifficultySelect = (item) => {
  selectedDifficulty.value = item.value
  showDifficultyFilter.value = false
  loadPapers(true)
}

const goToPaper = (paper) => {
  uni.navigateTo({
    url: `/pages-student/exam/exam?paperId=${paper.id}`
  })
}
</script>

<style lang="scss" scoped>
.library-page {
  min-height: 100vh;
  background-color: #f6f7f8;
  display: flex;
  flex-direction: column;
}

.search-bar {
  padding: 24rpx 32rpx;
  background-color: #fff;
}

.filter-bar {
  display: flex;
  padding: 24rpx 32rpx;
  background-color: #fff;
  border-top: 1rpx solid #f0f0f0;
  gap: 24rpx;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 24rpx;
  background-color: #f3f4f6;
  border-radius: 48rpx;
  font-size: 24rpx;
  color: #666;
}

.paper-list {
  flex: 1;
  padding: 32rpx;
  overflow: hidden;
}

.paper-item {
  margin-bottom: 24rpx;
}
</style>

