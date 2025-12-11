import { useQuery } from '@tanstack/react-query'
import { getUser } from './auth'

export const useAuth = () => {
	const { data: user, isLoading } = useQuery({
		queryKey: ['user'],
		queryFn: () => getUser(),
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
