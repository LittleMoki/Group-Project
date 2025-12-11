import { Route, Routes } from 'react-router-dom'
import AdminUsers from './components/AdminUsers'
import Cards from './components/Cards'
import Credits from './components/Credits'
import Profile from './components/Profile'
import Transactions from './components/Transactions'
import AdminDashboard from './module/AdminDashboard'
import Auth from './module/Auth'
import Dashboard from './module/Dashboard'
import ProtectedRoute from './ProtectedRoute'

export const AppRoutes = () => {
	return (
		<Routes>
			<Route index element={<Auth />} />
			<Route path='/admin' element={<AdminDashboard />}>
				<Route path='users' element={<AdminUsers />} />
				<Route path='credits' element={<Credits />} />
			</Route>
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
				<Route path='cards' element={<Cards />} />
				<Route path='settings' element={'Settings'} />
			</Route>
		</Routes>
	)
}
