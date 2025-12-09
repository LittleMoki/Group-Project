import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Route, Routes } from 'react-router-dom'
import Dashboard from './Dashboard'
import ProtectedRoute from './ProtectedRoute'
import Login from './ui/Login'
import Registration from './ui/Registration'

// Создаем клиент
const queryClient = new QueryClient()

function App() {
	return (
		<QueryClientProvider client={queryClient}>
			<Routes>
				<Route index element={<Registration />} />
				<Route path='/login' element={<Login />} />
				<Route path='/register' element={<Registration />} />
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
