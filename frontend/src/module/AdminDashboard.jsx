import { Box, Button, Grid, GridItem } from '@chakra-ui/react'

import Cookies from 'js-cookie'
import { Outlet, useNavigate } from 'react-router-dom'

const AdminDashboard = () => {
	const navigate = useNavigate()

	const handleLogout = () => {
		Cookies.remove('accessToken')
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
