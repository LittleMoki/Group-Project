import { applyForCard } from '../services/cards'
import {
	Button,
	Dialog,
	Input,
	Portal,
	Stack,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'


const CreateCard = createOverlay(props => {
	const { title, ...rest } = props
	const [cardNumber, setCardNumber] = useState('')
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: applyForCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			props.onOpenChange?.({ open: false })
			setCardNumber('')
		},
		onError: error => {
			console.error('Error applying for card:', error)
		},
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ card_number: cardNumber })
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
										value={cardNumber}
										onChange={e => setCardNumber(e.target.value)}
										type='number'
										placeholder='Enter card number'
										required
										min='16'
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

export default CreateCard
