import { Button, Field, Flex, Input, Stack } from '@chakra-ui/react'

import { Toaster, toaster } from '../components/ui/toaster'
import { useMutation } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

// Функция для отправки данных на бэкенд
const loginUser = async userData => {
	const response = await fetch('/api/login/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(userData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.message || 'Login failed')
	}

	return response.json()
}

const Login = () => {
	const [userName, setUserName] = useState('')
	const [password, setPassword] = useState('')
	const navigate = useNavigate()

	const mutation = useMutation({
		mutationFn: loginUser,
		onSuccess: data => {
			Cookies.set('accessToken', data.token, {
				expires: 1,
				secure: true,
				sameSite: 'strict',
			})

			navigate('/dashboard/profile')
		},
		onError: error => {
			toaster.create({
				title: 'Login Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const handleSubmit = event => {
		event.preventDefault()
		mutation.mutate({ username: userName, password })
	}

	return (
		<form onSubmit={handleSubmit}>
			<Toaster />
			<Stack gap='4' w='full'>
				<Field.Root>
					<Field.Label>User Name</Field.Label>
					<Input
						type='text'
						value={userName}
						onChange={e => setUserName(e.target.value)}
						required
					/>
				</Field.Root>
				<Field.Root>
					<Field.Label>Password</Field.Label>
					<Input
						type='password'
						value={password}
						onChange={e => setPassword(e.target.value)}
						required
					/>
				</Field.Root>
			</Stack>
			<Flex justify='end' mt={6}>
				<Button
					variant='solid'
					colorScheme='blue'
					type='submit'
					isLoading={mutation.isPending}
				>
					Sign In
				</Button>
			</Flex>
		</form>
	)
}

export default Login
