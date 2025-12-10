import { Button } from '@chakra-ui/react'
import contactDialog from './GetCredit'

const GetCreditButton = () => {
	return (
		<>
			<Button
				onClick={() => {
					contactDialog.open('form', { title: 'Credit credantials' })
				}}
			>
				Get credit
			</Button>
			<contactDialog.Viewport />
		</>
	)
}

export default GetCreditButton
