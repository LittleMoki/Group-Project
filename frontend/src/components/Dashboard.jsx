import { Button, Flex, Heading, Text } from '@chakra-ui/react'
import Cookies from 'js-cookie'
import { useNavigate } from 'react-router-dom'

const Dashboard = () => {
	const navigate = useNavigate()

	const handleLogout = () => {
		// Удаляем токен из cookie
		Cookies.remove('accessToken')
		// Перенаправляем на страницу входа
		navigate('/login')
	}

	return (
		<Flex minH='100vh' align='center' justify='center' direction='column'>
			<Heading>Welcome to the Dashboard!</Heading>
			<Text mt={4}>You are successfully logged in.</Text>
			<Button mt={6} colorScheme='red' onClick={handleLogout}>
				Logout
			</Button>
		</Flex>
	)
}

export default Dashboard
