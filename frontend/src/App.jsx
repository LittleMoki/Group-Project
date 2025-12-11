import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Route, Routes } from 'react-router-dom'
import { Auth } from './components/Auth'
import Dashboard from './components/Dashboard'
import Credits from './module/Credits'
import { Profile } from './module/Profile'
import Transactions from './module/Transactions'
import ProtectedRoute from './ProtectedRoute'
import Cards from './module/Cards'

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
				>
					<Route path='profile' element={<Profile />} />
					<Route path='transactions' element={<Transactions />} />
					<Route path='credits' element={<Credits />} />
					<Route path='settings' element={'Settings'} />
					<Route path='cards' element={<Cards/>} />
				</Route>
			</Routes>
		</QueryClientProvider>
	)
}

export default App
