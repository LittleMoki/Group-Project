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
import { Toaster, toaster } from '../components/ui/toaster'

const payForCredit = async ({ id, amount, paymentType }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	let url = `/api/credits/${id}/pay/`
	const options = {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
	}

	if (paymentType === 'full') {
		url = `/api/credits/${id}/repay-full/`
	} else {
		// Для обычного платежа добавляем тело запроса
		options.body = JSON.stringify({ amount })
	}

	const response = await fetch(url, options)

	if (!response.ok) {
		const errorData = await response.json()
		const errorMessage =
			errorData.detail || errorData.message || 'Failed to pay for credit'
		// Для ошибок валидации бэкенд может возвращать объект с полями
		if (typeof errorData === 'object' && errorData.amount) {
			throw new Error(errorData.amount[0])
		}
		throw new Error(errorMessage)
	}

	return response.json()
}

const CreditPay = createOverlay(props => {
	const { title, id, ...rest } = props
	const [amount, setAmount] = useState('')
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: payForCredit,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['credits'] })
			queryClient.invalidateQueries({ queryKey: ['profile'] })
			props.onOpenChange?.({ open: false })
			setAmount('')
		},
		onError: error => {
			toaster.create({
				title: 'Payment Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const handleSubmit = (e, paymentType) => {
		e.preventDefault()
		mutation.mutate({ id, amount, paymentType })
	}

	return (
		<Dialog.Root {...rest}>
			<Portal>
				<Dialog.Backdrop />
				<Dialog.Positioner>
					<Toaster />
					<Dialog.Content>
						{title && (
							<Dialog.Header>
								<Dialog.Title>{title}</Dialog.Title>
							</Dialog.Header>
						)}
						<Dialog.Body>
							<Stack gap='4'>
								<form onSubmit={e => handleSubmit(e, 'default')}>
									<Stack gap='4'>
										<Input
											value={amount}
											onChange={e => setAmount(e.target.value)}
											type='number'
											placeholder='Enter custom amount'
											required
										/>
										<Button type='submit' isLoading={mutation.isPending}>
											Pay Amount
										</Button>
										<Button
											colorScheme='red'
											onClick={e => handleSubmit(e, 'full')}
											isLoading={mutation.isPending}
										>
											Pay Full Credit
										</Button>
									</Stack>
								</form>
							</Stack>
						</Dialog.Body>
					</Dialog.Content>
				</Dialog.Positioner>
			</Portal>
		</Dialog.Root>
	)
})

export default CreditPay
