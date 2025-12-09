import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import App from './App'
import './index.css'
import { Provider } from './components/ui/provider';

const root = document.getElementById('root')

ReactDOM.createRoot(root).render(
	<BrowserRouter>
		<Provider>
      <App />
    </Provider>
	</BrowserRouter>
)
