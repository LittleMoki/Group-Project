import { Button } from '@chakra-ui/react'
import GetCredit from './GetCredit'

const GetCreditButton = () => {
	return (
		<>
			<Button
				onClick={() => {
					GetCredit.open('form', { title: 'Credit credantials' })
				}}
			>
				Get credit
			</Button>
			<GetCredit.Viewport />
		</>
	)
}

export default GetCreditButton
