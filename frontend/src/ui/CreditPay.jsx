import {
	Button,
	Dialog,
	Input,
	Portal,
	Select,
	Spinner,
	Stack,
	createListCollection,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { fetchCards } from '../services/cards'
import { payCreditInFull, payCreditPartially } from '../services/credits'

const CreditPay = createOverlay(props => {
	const { title, id, ...rest } = props
	const [amount, setAmount] = useState('')
	const [selectedCard, setSelectedCard] = useState([])
	const dialogContentRef = useRef(null)
	const queryClient = useQueryClient()

	const { data: cards, isLoading: isLoadingCards } = useQuery({
		queryKey: ['cards'],
		queryFn: fetchCards,
	})

	const collection = useMemo(() => {
		return createListCollection({
			items: cards ?? [],
			itemToString: card =>
				`**** **** **** ${card.card_number.slice(-4)} - Balance: ${
					card.balance
				}`,
			itemToValue: card => card.id.toString(),
		})
	}, [cards])

	useEffect(() => {
		if (cards && cards.length > 0 && selectedCard.length === 0) {
			setSelectedCard([cards[0].id.toString()])
		}
	}, [cards, selectedCard])

	const onPaymentSuccess = () => {
		queryClient.invalidateQueries({ queryKey: ['credits'] })
		queryClient.invalidateQueries({ queryKey: ['profile'] })
		queryClient.invalidateQueries({ queryKey: ['transactions'] })
		setAmount('')
		props.onOpenChange?.({ open: false })
	}

	const onPaymentError = error => {
		toaster.create({
			title: 'Payment Failed',
			description: error.message,
			type: 'error',
		})
	}

	const partialPaymentMutation = useMutation({
		mutationFn: payCreditPartially,
		onSuccess: onPaymentSuccess,
		onError: onPaymentError,
	})

	const fullPaymentMutation = useMutation({
		mutationFn: payCreditInFull,
		onSuccess: () => {
			onPaymentSuccess()
			// No need to reset amount for full payment
		},
		onError: onPaymentError,
	})

	const handleSubmit = (e, paymentType) => {
		e.preventDefault()
		mutation.mutate({ id, amount, paymentType, card_id: selectedCard[0] })
	}

	const handlePartialSubmit = e => {
		e.preventDefault()
		partialPaymentMutation.mutate({ id, amount, card_id: selectedCard[0] })
	}

	const handleFullSubmit = e => {
		e.preventDefault()
		fullPaymentMutation.mutate({ id, card_id: selectedCard[0] })
	}

	return (
		<Dialog.Root {...rest}>
			<Portal>
				<Dialog.Backdrop />
				<Dialog.Positioner>
					<Dialog.Content ref={dialogContentRef}>
						<Toaster />
						{title && (
							<Dialog.Header>
								<Dialog.Title>{title}</Dialog.Title>
							</Dialog.Header>
						)}
						<Dialog.Body>
							<Stack gap='4'>
								<form onSubmit={handlePartialSubmit}>
									<Stack gap='4' spacing={4}>
										<Select.Root
											collection={collection}
											size='md'
											value={selectedCard}
											onValueChange={details => setSelectedCard(details.value)}
											required
											disabled={isLoadingCards}
										>
											<Select.Label>Choose card</Select.Label>
											<Select.Control>
												<Select.Trigger>
													<Select.ValueText placeholder='Select card for payment' />
												</Select.Trigger>
												<Select.IndicatorGroup>
													{isLoadingCards && (
														<Spinner
															size='xs'
															borderWidth='1.5px'
															color='fg.muted'
														/>
													)}
													<Select.Indicator />
												</Select.IndicatorGroup>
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
											value={amount}
											onChange={e => setAmount(e.target.value)}
											type='number'
											placeholder='Enter custom amount'
											required
										/>
										<Button
											type='submit'
											isLoading={partialPaymentMutation.isPending}
										>
											Pay Amount
										</Button>
										<Button
											variant='outline'
											colorScheme='red'
											onClick={handleFullSubmit}
											isLoading={fullPaymentMutation.isPending}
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
