import { Button } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { applyForCard } from '../services/cards'
import { toaster } from './../components/ui/toaster'

const CreateCardButton = () => {
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: applyForCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			toaster.create({
				title: 'Delete Success',
				description: 'Card deleted successfully.',
				type: 'success',
			})
		},
		onError: error => {
			console.error('Error applying for card:', error)
		},
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate()
	}

	return (
		<Button onClick={handleSubmit} isLoading={mutation.isPending}>
			Apply for new card
		</Button>
	)
}

export default CreateCardButton
