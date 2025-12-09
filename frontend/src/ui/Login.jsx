import { Button, Card, Field, Flex, Input, Stack } from '@chakra-ui/react'

import { useMutation } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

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
			console.log('Login successful:', data)

			// ВНИМАНИЕ: Этот способ уязвим для XSS-атак.
			// Рекомендуется, чтобы HttpOnly cookie устанавливал бэкенд.
			// Сохраняем токен в cookie на 1 день.
			Cookies.set('accessToken', data.token, {
				expires: 1,
				secure: true,
				sameSite: 'strict',
			})

			navigate('/dashboard')
		},
		onError: error => {
			// Ошибки уже обрабатываются через mutation.isError, но здесь можно добавить логирование
			console.error('Login failed:', error.message)
		},
	})

	const handleSubmit = event => {
		event.preventDefault()
		mutation.mutate({ username: userName, password })
	}

	return (
		<Flex minH='100vh' align='center' justify='center'>
			<Card.Root maxW='sm'>
				<Card.Header>
					<Card.Title>Sign in</Card.Title>
					<Card.Description>Enter your credentials to sign in</Card.Description>
				</Card.Header>
				<form onSubmit={handleSubmit}>
					<Card.Body>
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
						{mutation.isError && (
							<p style={{ color: 'red', marginTop: '10px' }}>
								Error: {mutation.error.message}
							</p>
						)}
					</Card.Body>
					<Card.Footer justifyContent='end'>
						<Link to={'/register'}>You have not an account?</Link>
						<Button
							variant='solid'
							type='submit'
							isLoading={mutation.isPending}
						>
							Sign In
						</Button>
					</Card.Footer>
				</form>
			</Card.Root>
		</Flex>
	)
}

export default Login
