import { useQuery } from '@tanstack/react-query'
import { fetchProfile } from './profile'

export const useAuth = () => {
	const { data: user, isLoading } = useQuery({
		queryKey: ['user'],
		queryFn: () => fetchProfile(),
		staleTime: 5 * 60 * 1000,
		retry: false,
		refetchOnWindowFocus: false,
	})

	return {
		user,
		isLoading,
		isAuthenticated: !!user,
		isAdmin: user?.role === 'ADMIN',
	}
}
