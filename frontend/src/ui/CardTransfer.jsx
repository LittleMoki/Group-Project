import {
	Button,
	Dialog,
	Input,
	Portal,
	Select,
	Stack,
	createListCollection,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { useMemo, useRef, useState } from 'react'
import { Toaster, toaster } from './../components/ui/toaster'

const applyForTransfer = async creditData => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/cards/transfer/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify(creditData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(
			errorData.non_field_errors  || 'Failed to apply for credit'
		)
	}

	return response.json()
}

const CardTransfer = createOverlay(props => {
	const { title, data, ...rest } = props
	const [amount, setAmount] = useState('')
	const [toCardNumber, setToCardNumber] = useState('')
	const [selectedCard, setSelectedCard] = useState([])
	const dialogContentRef = useRef(null)

	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: applyForTransfer,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			queryClient.invalidateQueries({ queryKey: ['transactions'] })
			setAmount('')
			setToCardNumber('')
			setSelectedCard([])
		},
		onError: error => {
			toaster.create({
				title: 'Login Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const collection = useMemo(() => {
		return createListCollection({
			items: data ?? [],
			itemToString: card =>
				`**** **** **** ${card.card_number.slice(-4)} - Balance: ${
					card.balance
				}`,
			itemToValue: card => card.card_number,
		})
	}, [data])

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({
			from_card_number: selectedCard[0],
			to_card_number: toCardNumber,
			amount: amount,
		})
	}

	return (
		<Dialog.Root {...rest}>
			<Toaster />
			<Portal>
				<Dialog.Backdrop />
				<Dialog.Positioner>
					<Dialog.Content ref={dialogContentRef}>
						{title && (
							<Dialog.Header>
								<Dialog.Title>{title}</Dialog.Title>
							</Dialog.Header>
						)}
						<Dialog.Body>
							<form onSubmit={handleSubmit}>
								<Stack gap='4'>
									<Select.Root
										collection={collection}
										size='md'
										value={selectedCard}
										onValueChange={details => setSelectedCard(details.value)}
										required
									>
										<Select.Label>Choose card</Select.Label>
										<Select.Control>
											<Select.Trigger>
												<Select.ValueText placeholder='Select card for payment' />
											</Select.Trigger>
										</Select.Control>
										<Portal container={dialogContentRef}>
											<Select.Positioner>
												<Select.Content>
													{collection.items.map((card, index) => (
														<Select.Item item={card} key={index}>
															{`**** **** **** ${card.card_number.slice(
																-4
															)} - Balance: ${card.balance}`}
															<Select.ItemIndicator />
														</Select.Item>
													))}
												</Select.Content>
											</Select.Positioner>
										</Portal>
									</Select.Root>
									<Input
										value={toCardNumber}
										onChange={e => setToCardNumber(e.target.value)}
										type='text'
										placeholder='Enter destination card number'
										required
									/>
									<Input
										value={amount}
										onChange={e => setAmount(e.target.value)}
										type='number'
										placeholder='Enter amount'
										required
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

export default CardTransfer
