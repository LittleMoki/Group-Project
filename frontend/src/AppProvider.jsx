import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import { Provider as UIProvider } from './components/ui/provider'

// Создаем клиент один раз
const queryClient = new QueryClient()

export const AppProvider = ({ children }) => {
	return (
		<BrowserRouter>
			<QueryClientProvider client={queryClient}>
				<UIProvider>{children}</UIProvider>
			</QueryClientProvider>
		</BrowserRouter>
	)
}
