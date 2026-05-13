import { createApp } from 'vue'
import { ElButton } from 'element-plus/es/components/button/index'
import { ElDatePicker } from 'element-plus/es/components/date-picker/index'
import { ElDialog } from 'element-plus/es/components/dialog/index'
import { ElForm, ElFormItem } from 'element-plus/es/components/form/index'
import { ElInput } from 'element-plus/es/components/input/index'
import { ElInputNumber } from 'element-plus/es/components/input-number/index'
import { ElOption, ElSelect } from 'element-plus/es/components/select/index'
import { ElSwitch } from 'element-plus/es/components/switch/index'
import { ElTable, ElTableColumn } from 'element-plus/es/components/table/index'
import { ElTag } from 'element-plus/es/components/tag/index'
import { ElUpload } from 'element-plus/es/components/upload/index'
import 'element-plus/es/components/button/style/css'
import 'element-plus/es/components/date-picker/style/css'
import 'element-plus/es/components/dialog/style/css'
import 'element-plus/es/components/form/style/css'
import 'element-plus/es/components/input/style/css'
import 'element-plus/es/components/input-number/style/css'
import 'element-plus/es/components/select/style/css'
import 'element-plus/es/components/switch/style/css'
import 'element-plus/es/components/table/style/css'
import 'element-plus/es/components/tag/style/css'
import 'element-plus/es/components/upload/style/css'
import App from './App.vue'
import router from './router'
import './styles.css'

const app = createApp(App)

app.use(router)
app.component(ElButton.name!, ElButton)
app.component(ElDatePicker.name!, ElDatePicker)
app.component(ElDialog.name!, ElDialog)
app.component(ElForm.name!, ElForm)
app.component(ElFormItem.name!, ElFormItem)
app.component(ElInput.name!, ElInput)
app.component(ElInputNumber.name!, ElInputNumber)
app.component(ElOption.name!, ElOption)
app.component(ElSelect.name!, ElSelect)
app.component(ElSwitch.name!, ElSwitch)
app.component(ElTable.name!, ElTable)
app.component(ElTableColumn.name!, ElTableColumn)
app.component(ElTag.name!, ElTag)
app.component(ElUpload.name!, ElUpload)

app.mount('#app')
