import { defineStore } from 'pinia'

export const useExperimentTypeBStore = defineStore('experimentTypeB', {
  state: () => ({
    selectedImagePath: '',
    stageObjects: [] // [{ title: string, text: string }]
  }),
  actions: {
    setSelectedImagePath(path) {
      this.selectedImagePath = path || ''
    },
    setStageObjects(arr) {
      if (Array.isArray(arr)) {
        this.stageObjects = arr.map((o, idx) => ({
          title: (o?.title ?? `阶段 ${idx + 1}`).toString(),
          text: (o?.text ?? '').toString()
        }))
      }
    }
  }
})


