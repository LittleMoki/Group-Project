import { Button } from '@chakra-ui/react'
import GetCredit from './GetCredit'
import CreateCard from './CreateCard'

const CreateCardButton = () => {
	return (
		<>
			<Button
				onClick={() => {
					CreateCard.open('form', { title: 'Card credantials' })
				}}
			>
				Create card
			</Button>
			<CreateCard.Viewport />
		</>
	)
}

export default CreateCardButton
