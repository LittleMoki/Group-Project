import {
	Button,
	Dialog,
	Input,
	Portal,
	Stack,
	createOverlay,
} from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useRef, useState } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { withdrawFromCard } from '../services/cards'

const Withdraw = createOverlay(props => {
	const { title, cardId, finalFocusRef, ...rest } = props
	const [amount, setAmount] = useState('')
	const dialogContentRef = useRef(null)
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: withdrawFromCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			queryClient.invalidateQueries({ queryKey: ['transactions'] })
			queryClient.invalidateQueries({ queryKey: ['profile'] })
			toaster.create({
				title: 'Success',
				description: 'Withdrawal successful.',
				type: 'success',
			})
			setAmount('')
			props.onOpenChange?.({ open: false })
		},
		onError: error => {
			toaster.create({
				title: 'Withdrawal Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ card_id: cardId, amount })
	}

	return (
		<Dialog.Root {...rest} finalFocusRef={finalFocusRef}>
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
							<form onSubmit={handleSubmit}>
								<Stack gap='4'>
									<Input
										value={amount}
										onChange={e => setAmount(e.target.value)}
										type='number'
										placeholder='Enter amount'
										required
										min='0.01'
										step='0.01'
									/>
									<Button type='submit' isLoading={mutation.isPending}>
										Withdraw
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

export default Withdraw
