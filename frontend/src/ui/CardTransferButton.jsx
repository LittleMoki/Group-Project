import { Button } from '@chakra-ui/react'
import CardTransfer from './CardTransfer'
import CreditPay from './CreditPay'

const CardTransferButton = ({data}) => {
	return (
		<>
			<Button
				onClick={() => {
					CardTransfer.open('form', { title: 'Card transfer', data })
				}}
			>
				Transfer Funds
			</Button>
			<CardTransfer.Viewport />
		</>
	)
}

export default CardTransferButton
