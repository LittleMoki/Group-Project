import {
	Button,
	Dialog,
	Input,
	Portal,
	Stack,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { useState } from 'react'

const applyForCredit = async creditData => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/credits/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify(creditData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.detail || 'Failed to apply for credit')
	}

	return response.json()
}

const contactDialog = createOverlay(props => {
	const { title, ...rest } = props
	const [amount, setAmount] = useState('')
	const [months, setMonths] = useState('')
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: applyForCredit,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['credits'] })
			props.onOpenChange?.({ open: false })
			setAmount('')
			setMonths('')
		},
		onError: error => {
			console.error('Error applying for credit:', error)
		},
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ amount, months })
	}

	return (
		<Dialog.Root {...rest}>
			<Portal>
				<Dialog.Backdrop />
				<Dialog.Positioner>
					<Dialog.Content>
						{title && (
							<Dialog.Header>
								<Dialog.Title>{title}</Dialog.Title>
							</Dialog.Header>
						)}
						<Dialog.Body>
							<form onSubmit={handleSubmit}>
								<Stack gap='4'>
									<Input
										value={amount}
										onChange={e => setAmount(e.target.value)}
										type='number'
										placeholder='Enter amount'
										required
									/>
									<Input
										value={months}
										onChange={e => setMonths(e.target.value)}
										type='number'
										placeholder='Enter number of months'
										required
										min='1'
										max='60'
									/>
									<Button type='submit' isLoading={mutation.isPending}>
										Submit
									</Button>
								</Stack>
							</form>
						</Dialog.Body>
					</Dialog.Content>
				</Dialog.Positioner>
			</Portal>
		</Dialog.Root>
	)
})

export default contactDialog
