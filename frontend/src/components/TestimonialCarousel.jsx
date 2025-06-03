import { useState, useEffect } from 'react';

/**
 * Testimonial Carousel Component
 * Displays rotating testimonials with user information and quotes
 */
const TestimonialCarousel = () => {
  // Testimonial data
  const testimonials = [
    {
      name: 'Tasha, 25',
      position: 'UI/UX @ Self Employed',
      image: '/tasha-profile.jpg', // Using local image from public directory
      quote: 'Interviews used to stress me out big time, but IntelliPrep made it super easy. No joke, it helped me nail every system design question during my interviews. I landed a $220k position, and it\'s all thanks to this app. This app is great!'
    },
    {
      name: 'Megan, 26',
      position: 'Project Manager @ Agentic Future',
      image: '/megan-profile.jpg', // Using local image from public directory
      quote: 'Before I found IntelliPrep, preparing for project management interviews was overwhelming. This tool helped me nail all the behavioral questions and the project lifecycle scenarios like a pro. Thanks to IntelliPrep, I landed a $140k role at Agentic Future! No fluff, just straight results—this tool is a must-have!'
    },
    {
      name: 'James, 50',
      position: 'Sales Executive @ IBVNM',
      image: '/james-profile.jpg', // Using local image from public directory
      quote: 'I was skeptical about using AI for career coaching, but IntelliPrep blew me away. It helped me navigate through all the sales strategy and negotiation questions during my IBVNM interviews, and I landed a $330k sales exec job. Thanks to this tool, now I can actually enjoy my life and buy everything I want.'
    },
    {
      name: 'Michael, 28',
      position: 'Sr. Software Engineer @ CompetitorMarketplaces',
      image: '/michael-profile.jpg', // Using local image path for the uploaded profile picture
      quote: 'IntelliPrep was a game-changer for my technical interviews. The AI-generated questions were spot-on for my target role, and the feedback helped me identify weak areas. After just two weeks of practice, I aced my interview and landed a senior position with a $195k package!'
    }
  ];

  // State for current testimonial index
  const [currentIndex, setCurrentIndex] = useState(0);
  
  // Auto-rotate testimonials
  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentIndex((prevIndex) => (prevIndex + 1) % testimonials.length);
    }, 8000); // Change testimonial every 8 seconds
    
    return () => clearInterval(interval);
  }, [testimonials.length]);
  
  // Manual navigation
  const goToTestimonial = (index) => {
    setCurrentIndex(index);
  };
  
  return (
    <div className="testimonial-container">
      <div className="testimonial-content">
        <div className="testimonial-avatar">
          <img 
            src={testimonials[currentIndex].image} 
            alt={`${testimonials[currentIndex].name} avatar`}
            className="avatar-img"
          />
        </div>
        
        <div className="testimonial-info">
          <h3 className="testimonial-name">{testimonials[currentIndex].name}</h3>
          <p className="testimonial-position">{testimonials[currentIndex].position}</p>
        </div>
        
        <blockquote className="testimonial-quote">
          "{testimonials[currentIndex].quote}"
        </blockquote>
        
        <div className="testimonial-dots">
          {testimonials.map((_, index) => (
            <button 
              key={index}
              className={`testimonial-dot ${index === currentIndex ? 'active' : ''}`}
              onClick={() => goToTestimonial(index)}
              aria-label={`Go to testimonial ${index + 1}`}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

export default TestimonialCarousel;
