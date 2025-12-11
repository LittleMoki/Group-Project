import { Route, Routes } from 'react-router-dom'
import AdminRoute from './AdminRoute'
import AdminUsers from './components/AdminUsers'
import Cards from './components/Cards'
import Credits from './components/Credits'
import Profile from './components/Profile'
import Transactions from './components/Transactions'
import GuestRoute from './GuestRoute'
import AdminDashboard from './module/AdminDashboard'
import Auth from './module/Auth'
import Dashboard from './module/Dashboard'
import ProtectedRoute from './ProtectedRoute'

export const AppRoutes = () => {
	return (
		<Routes>
			<Route
				index
				element={
					<GuestRoute>
						<Auth />
					</GuestRoute>
				}
			/>
			<Route
				path='/admin'
				element={
					<AdminRoute>
						<AdminDashboard />
					</AdminRoute>
				}
			>
				<Route path='users' element={<AdminUsers />} />
				<Route path='credits' element={<Credits />} />
				<Route path='cards' element={<Cards />} />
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
			</Route>
		</Routes>
	)
}
