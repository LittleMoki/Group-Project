import { Alert } from '@chakra-ui/react'
import React from 'react'

const Error = ({ message }) => {
	return (
		<Alert.Root status='error'>
			<Alert.Indicator />
			<Alert.Content>
				<Alert.Title>Error</Alert.Title>
				<Alert.Description>{message}</Alert.Description>
			</Alert.Content>
		</Alert.Root>
	)
}

export default Error
