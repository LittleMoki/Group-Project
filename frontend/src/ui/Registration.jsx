import { Button, Card, Field, Flex, Input, Stack } from '@chakra-ui/react'

import { useMutation } from '@tanstack/react-query'
import { useState } from 'react'
import { Link } from 'react-router-dom'

// Функция для отправки данных на бэкенд
const registerUser = async userData => {
	const response = await fetch('/api/register/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(userData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.message || 'Registration failed')
	}

	return response.json()
}

const Registration = () => {
	const [userName, setUserName] = useState('')
	const [email, setEmail] = useState('')
	const [password, setPassword] = useState('')

	const mutation = useMutation({
		mutationFn: registerUser,
		onSuccess: data => {
			console.log('Registration successful:', data)
			// TODO: Redirect user or show success message
		},
	})

	const handleSubmit = event => {
		event.preventDefault()
		mutation.mutate({ username: userName, email, password })
	}

	return (
		<Flex minH='100vh' align='center' justify='center'>
			<Card.Root maxW='sm'>
				<Card.Header>
					<Card.Title>Sign up</Card.Title>
					<Card.Description>
						Fill in the form below to create an account
					</Card.Description>
				</Card.Header>
				<form onSubmit={handleSubmit}>
					<Card.Body>
						<Stack gap='4' w='full'>
							<Field.Root>
								<Field.Label>User Name</Field.Label>
								<Input
									value={userName}
									onChange={e => setUserName(e.target.value)}
									required
								/>
							</Field.Root>
							<Field.Root>
								<Field.Label>Email</Field.Label>
								<Input
									type='email'
									value={email}
									onChange={e => setEmail(e.target.value)}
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
						<Link to={'/login'}>Already have an account?</Link>
						<Button
							variant='solid'
							type='submit'
							isLoading={mutation.isPending}
						>
							Sign up
						</Button>
					</Card.Footer>
				</form>
			</Card.Root>
		</Flex>
	)
}

export default Registration
