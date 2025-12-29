import { ref, nextTick } from 'vue'

/**
 * 使用导航栏高度的composable
 * @param {Ref} navBarRef - NavBar组件的ref
 * @returns {Ref} navBarHeight - 导航栏总高度
 */
export function useNavBarHeight(navBarRef) {
  const navBarHeight = ref(0)

  const updateNavBarHeight = async () => {
    await nextTick()
    if (navBarRef.value) {
      navBarHeight.value = navBarRef.value.navBarTotalHeight
    }
  }

  return {
    navBarHeight,
    updateNavBarHeight
  }
}