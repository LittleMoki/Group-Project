import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Route, Routes } from 'react-router-dom'
import Dashboard from './components/Dashboard'
import ProtectedRoute from './ProtectedRoute'
import { Auth } from './components/Auth'

// Создаем клиент
const queryClient = new QueryClient()

function App() {
	return (
		<QueryClientProvider client={queryClient}>
			<Routes>
				<Route index element={<Auth />} />
				<Route
					path='/dashboard'
					element={
						<ProtectedRoute>
							<Dashboard />
						</ProtectedRoute>
					}
				/>
			</Routes>
		</QueryClientProvider>
	)
}

export default App
