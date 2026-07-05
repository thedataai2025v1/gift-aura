import { StaticPage } from "./StaticPage";

export function PrivacyPolicy() {
  return (
    <StaticPage title="Privacy policy">
      <p>
        We collect only the information needed to process your orders — your name, contact details, delivery
        address, and order history. We never sell your personal information to third parties.
      </p>
      <p>
        Payment details are handled directly by Razorpay and are never stored on our servers. We use cookies solely
        to keep you signed in and to remember your cart.
      </p>
      <p>You can request a copy of your data, or ask us to delete your account, by contacting hello@giftaura.in.</p>
    </StaticPage>
  );
}
