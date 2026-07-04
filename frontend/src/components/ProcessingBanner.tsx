interface ProcessingBannerProps {

  message: string;

  error?: string | null;

}



export function ProcessingBanner({ message, error }: ProcessingBannerProps) {

  if (error) {

    return <div className="banner banner-error">{error}</div>;

  }



  return (

    <div className="banner banner-processing">

      <span className="spinner" />

      {message}

    </div>

  );

}

