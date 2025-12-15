import {
	Button,
	Dialog,
	Input,
	Portal,
	Select,
	Stack,
	Toast,
	createListCollection,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useMemo, useRef, useState } from 'react'
import { applyForCredit } from '../services/credits'
import { fetchCards } from './../services/cards'
import { Toaster, toaster } from './../components/ui/toaster'

const GetCredit = createOverlay(props => {
	const { title, ...rest } = props
	const [amount, setAmount] = useState('')
	const [months, setMonths] = useState('')
	const [selectedCard, setSelectedCard] = useState([])
	const queryClient = useQueryClient()
	const dialogContentRef = useRef(null)

	const mutation = useMutation({
		mutationFn: applyForCredit,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['credits'] })
			setAmount('')
			setMonths('')
			toaster.create({
				title: 'Credit Successful',
				description: 'Your credit application has been pending.',
				type: 'success',
			})
		},
		onError: error => {
			toaster.create({
				title: 'Credit Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const { data } = useQuery({
		queryKey: ['cards'],
		queryFn: fetchCards,
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ amount, months, card_id: selectedCard[0] })
	}

	const collection = useMemo(() => {
		return createListCollection({
			items: data ?? [],
			itemToString: card =>
				`**** **** **** ${card.card_number.slice(-4)} - Balance: ${
					card.balance
				}`,
			itemToValue: card => card.id,
		})
	}, [data])
	return (
		<Dialog.Root {...rest}>
			<Toaster />
			<Portal >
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

export default GetCredit
