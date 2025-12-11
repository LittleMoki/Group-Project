import { Box, Button, Grid, GridItem } from '@chakra-ui/react'

import { useQueryClient } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { Outlet, useNavigate } from 'react-router-dom'

const AdminDashboard = () => {
	const navigate = useNavigate()
	const queryClient = useQueryClient()

	const handleLogout = () => {
		Cookies.remove('accessToken')
		// Очищаем кэш React Query, чтобы удалить данные старого пользователя
		queryClient.removeQueries({ queryKey: ['user'] })
		navigate('/')
	}

	return (
		<Grid
			minH='100vh'
			templateRows='repeat(2, 1fr)'
			templateColumns='repeat(5, 1fr)'
			gap={4}
		>
			<GridItem rowSpan={2} colSpan={1}>
				<Box px={5}>
					<Button
						w='full'
						mt={3}
						colorScheme='red'
						onClick={() => navigate('/admin/users')}
					>
						Users
					</Button>
					<Button
						w='full'
						mt={3}
						colorScheme='red'
						onClick={() => navigate('/admin/credits')}
					>
						Credits
					</Button>
					<Button
						w='full'
						mt={3}
						colorScheme='red'
						onClick={() => navigate('/admin/cards')}
					>
						Cards
					</Button>
					<Button w='full' my={3} colorScheme='red' onClick={handleLogout}>
						Logout
					</Button>
				</Box>
			</GridItem>
			<GridItem colSpan={4}>
				<Outlet />
			</GridItem>
		</Grid>
	)
}

export default AdminDashboard
