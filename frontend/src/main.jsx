import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'
import { AppProvider } from './AppProvider'

const root = document.getElementById('root')

ReactDOM.createRoot(root).render(
	<AppProvider>
		<App />
	</AppProvider>
)
